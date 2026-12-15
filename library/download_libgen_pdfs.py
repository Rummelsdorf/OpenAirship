#!/usr/bin/env python3
"""Download the PDFs listed in a saved Library Genesis search-results page.

The input is a browser-saved libgen.bz results page such as
``Library Genesis.html``.  Each table row carries an ``.ads.php?md5=...``
("Libgen") link -- the first mirror -- followed by the other mirrors
(sci-hub, libgen.xyz, libgen.pw, annas-archive, randombook).  This script
parses those rows, keeps the PDF entries, and for each entry tries the
mirrors in the order they appear in the page until one yields a valid PDF.

Mirror flows (all plain HTTP, no browser, stdlib only):

1. libgen.bz ``ads.php?md5=...`` -- interstitial page containing a
   ``get.php?md5=...&key=...`` link; that redirects to a ``booksdl`` CDN
   host serving the file as ``application/octet-stream``.
2. sci-hub -- the DOI page either serves the PDF directly or embeds/links
   it.  A bot-check (ALTCHA captcha) page is detected and that mirror
   fails fast.
3. libgen.xyz / libgen.pw / randombook.org -- identical Nuxt apps.
   ``GET /api/download/links-by-id?id=<md5>`` returns short-lived
   ``?l=<token>`` links; ``POST /api/decrypt?l=<token>`` on the token's
   host returns ``downloadLink: ./api/download?id=<md5>``, which serves
   the PDF (via libgen.download).  ``/api/download?id=<md5>`` is also
   tried directly as a last resort within the same mirror.
4. annas-archive -- tried as a direct PDF / download link; anti-bot
   responses (e.g. HTTP 500 from ddos-guard) fail that mirror.
5. Anything else -- treated as a direct file URL.

Downloads are sequential (polite, avoids rate-limit bans), streamed to a
``.part`` file, validated by the ``%PDF-`` magic and by MD5: the md5 in
the page *is* the MD5 of the file bytes, so a mismatch means that mirror
served something else -- it is kept only as a last-resort candidate while
the remaining mirrors are tried for an exact match.  Finished files are
recorded in ``<output-dir>/.libgen-downloads.json`` so re-runs skip work
already done (existing files are re-checked by MD5 before being trusted).

Usage:
    python3 download_libgen_pdfs.py                 # ./Library Genesis.html, 25 PDFs
    python3 download_libgen_pdfs.py --all           # Library Genesis*.html (all pages)
    python3 download_libgen_pdfs.py --dry-run --all # just list what would be fetched
    python3 download_libgen_pdfs.py --limit 3       # smoke test on the first 3
    python3 download_libgen_pdfs.py -o ~/pdfs "Library Genesis 2.html"
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from html.parser import HTMLParser
from http.cookiejar import CookieJar
from pathlib import Path

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)
PDF_MAGIC = b"%PDF-"
MD5_RE = r"[0-9a-f]{32}"
MANIFEST_NAME = ".libgen-downloads.json"
SCRIPT_DIR = Path(__file__).resolve().parent


class MirrorError(Exception):
    """This mirror could not deliver a valid PDF; try the next one."""


@dataclass
class Entry:
    md5: str
    file_id: str | None
    downloadname: str | None  # DOI-like name from the ads.php link, if any
    ext: str
    mirrors: list[str] = field(default_factory=list)  # in page order
    source: str = ""  # html file it came from


# --------------------------------------------------------------------------
# Parsing the saved results page
# --------------------------------------------------------------------------


class _Cell:
    __slots__ = ("text_parts", "links")

    def __init__(self) -> None:
        self.text_parts: list[str] = []
        self.links: list[str] = []

    @property
    def text(self) -> str:
        return re.sub(r"\s+", " ", "".join(self.text_parts)).strip()


class _RowParser(HTMLParser):
    """Collect table rows as lists of cells (text + hrefs, in order)."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[list[_Cell]] = []
        self._row: list[_Cell] | None = None
        self._cell: _Cell | None = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self._row = []
        elif tag == "td" and self._row is not None:
            self._cell = _Cell()
            self._row.append(self._cell)
        elif tag == "a" and self._cell is not None:
            href = dict(attrs).get("href")
            if href:
                self._cell.links.append(html.unescape(href))

    def handle_endtag(self, tag):
        if tag == "td":
            self._cell = None
        elif tag == "tr" and self._row is not None:
            self.rows.append(self._row)
            self._row = None
            self._cell = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.text_parts.append(data)


def _find_md5(urls: list[str]) -> str | None:
    for url in urls:
        for pat in (
            rf"ads\.php\?md5=({MD5_RE})",
            rf"/book/({MD5_RE})",
            rf"/md5/({MD5_RE})",
            rf"[?&]md5=({MD5_RE})",
        ):
            m = re.search(pat, url)
            if m:
                return m.group(1)
    return None


def parse_entries(path: Path) -> list[Entry]:
    """PDF entries of one saved page, in table order."""
    parser = _RowParser()
    parser.feed(path.read_text(encoding="utf-8", errors="replace"))
    parser.close()

    entries: list[Entry] = []
    for row in parser.rows:
        # Columns: title | author | publisher | year | lang | pages |
        #          size (file.php link) | ext | mirrors
        if len(row) < 9:
            continue
        ext = row[7].text.lower()
        if ext != "pdf":
            continue
        mirrors = row[8].links
        md5 = _find_md5(mirrors)
        if not md5:
            continue

        file_id = None
        for link in row[6].links:
            m = re.search(r"file\.php\?id=(\d+)", link)
            if m:
                file_id = m.group(1)
                break

        downloadname = None
        for link in mirrors:
            if "ads.php" in link:
                qs = urllib.parse.parse_qs(urllib.parse.urlparse(link).query)
                vals = qs.get("downloadname")
                if vals:
                    downloadname = vals[0]
                break

        entries.append(
            Entry(
                md5=md5,
                file_id=file_id,
                downloadname=downloadname,
                ext=ext,
                mirrors=mirrors,
                source=path.name,
            )
        )
    return entries


# --------------------------------------------------------------------------
# Filenames / file checks
# --------------------------------------------------------------------------

_BAD_CHARS = re.compile(r'[\\/:*?"<>|\x00-\x1f]')


def sanitize_filename(name: str, default: str) -> str:
    name = name.strip().split("/")[-1].split("\\")[-1]  # never escape out-dir
    name = _BAD_CHARS.sub("_", name).strip(" .")
    if not name:
        name = default
    # Keep names to a sane length while preserving the extension.
    suffix = Path(name).suffix
    stem = name[: -len(suffix)] if suffix else name
    if len(stem) > 180:
        name = stem[:180].rstrip(" .") + suffix
    return name


def fallback_filename(entry: Entry) -> str:
    parts = [p for p in (entry.file_id, entry.downloadname) if p]
    base = " - ".join(parts) if parts else entry.md5
    return sanitize_filename(f"{base}.pdf", f"{entry.md5}.pdf")


def _fix_header_encoding(value: str) -> str:
    """Undo latin-1 mis-decoding of a UTF-8 header value (http.client)."""
    try:
        return value.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return value


def filename_from_headers(headers) -> str | None:
    """Filename from Content-Disposition (prefer RFC 5987 filename*)."""
    cd = headers.get("Content-Disposition") if headers else None
    if not cd:
        return None
    cd = _fix_header_encoding(cd)
    m = re.search(r"filename\*\s*=\s*([^;]+)", cd, flags=re.I)
    if m:
        value = m.group(1).strip().strip('"')
        # Form: UTF-8''Airship%20Technology.pdf
        if "''" in value:
            value = value.split("''", 1)[1]
        return urllib.parse.unquote(value) or None
    m = re.search(r'filename\s*=\s*"([^"]+)"', cd, flags=re.I)
    if m:
        return m.group(1)
    m = re.search(r"filename\s*=\s*([^;\s]+)", cd, flags=re.I)
    return m.group(1) if m else None


def is_pdf_file(path: Path) -> bool:
    try:
        with path.open("rb") as fh:
            return fh.read(len(PDF_MAGIC)) == PDF_MAGIC
    except OSError:
        return False


def md5_of_file(path: Path) -> str:
    digest = hashlib.md5(usedforsecurity=False)
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def mirror_label(url: str) -> str:
    host = urllib.parse.urlparse(url).netloc or url
    if "ads.php" in url:
        return f"Libgen ({host})"
    if "sci-hub" in host:
        return f"Sci-Hub ({host})"
    if "annas-archive" in host:
        return f"Anna's Archive ({host})"
    return host


# --------------------------------------------------------------------------
# HTTP download machinery
# --------------------------------------------------------------------------


class Downloader:
    def __init__(self, timeout: float = 30.0) -> None:
        self.timeout = timeout
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(CookieJar())
        )

    def _request(self, url, referer=None, method="GET", data=None, accept=None):
        headers = {"User-Agent": USER_AGENT}
        if accept:
            headers["Accept"] = accept
        if referer:
            headers["Referer"] = referer
        return urllib.request.Request(url, headers=headers, method=method, data=data)

    def fetch_text(self, url, referer=None, limit=2_000_000) -> str:
        try:
            with self.opener.open(
                self._request(url, referer=referer), timeout=self.timeout
            ) as resp:
                return resp.read(limit + 1).decode("utf-8", errors="replace")
        except urllib.error.HTTPError as exc:
            raise MirrorError(f"HTTP {exc.code} {exc.reason}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise MirrorError(str(exc)) from exc

    def fetch_json(self, url, referer=None, method="GET", data=None):
        try:
            with self.opener.open(
                self._request(url, referer=referer, method=method, data=data,
                              accept="application/json"),
                timeout=self.timeout,
            ) as resp:
                body = resp.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as exc:
            raise MirrorError(f"HTTP {exc.code} {exc.reason}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise MirrorError(str(exc)) from exc
        if "banned" in body.lower():
            raise MirrorError("server reports a (temporary?) ban")
        try:
            return json.loads(body)
        except ValueError as exc:
            raise MirrorError(f"non-JSON response: {body[:80]!r}") from exc

    def download_pdf(self, url, part: Path, referer=None) -> tuple[str | None, int]:
        """Stream ``url`` to ``part``; succeed only on a real PDF.

        Returns (Content-Disposition filename or None, bytes written).
        The ``.part`` file is removed on any failure.
        """
        total = 0
        try:
            with self.opener.open(
                self._request(url, referer=referer), timeout=self.timeout
            ) as resp:
                cd_name = filename_from_headers(resp.headers)
                first = True
                with part.open("wb") as fh:
                    while True:
                        chunk = resp.read(256 * 1024)
                        if not chunk:
                            break
                        if first:
                            first = False
                            if PDF_MAGIC not in chunk[:1024]:
                                ctype = resp.headers.get_content_type()
                                raise MirrorError(
                                    f"not a PDF (content-type={ctype})"
                                )
                        fh.write(chunk)
                        total += len(chunk)
                if first or total == 0:
                    raise MirrorError("empty/non-PDF response")
            return cd_name, total
        except BaseException:
            # HTTP/network errors are normalised by download_pdf_checked.
            part.unlink(missing_ok=True)
            raise

    def download_pdf_checked(self, url, part: Path, referer=None):
        """download_pdf with HTTP/network errors normalised to MirrorError."""
        try:
            return self.download_pdf(url, part, referer=referer)
        except urllib.error.HTTPError as exc:
            part.unlink(missing_ok=True)
            raise MirrorError(f"HTTP {exc.code} {exc.reason}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            part.unlink(missing_ok=True)
            raise MirrorError(str(exc)) from exc


# --------------------------------------------------------------------------
# Per-mirror handlers.  Each returns (cd_filename, size) with the PDF in
# ``part`` or raises MirrorError.
# --------------------------------------------------------------------------


def handle_ads(dl: Downloader, entry: Entry, url: str, part: Path):
    """libgen.bz ads.php interstitial -> get.php -> booksdl CDN."""
    page = dl.fetch_text(url)
    m = re.search(r'href\s*=\s*"(get\.php\?[^"]+)"', page)
    if not m:
        m = re.search(r'((?:https?:)?//[^"\']*get\.php\?[^"\']+|get\.php\?[^"\']+)', page)
    if not m:
        raise MirrorError("no get.php link on ads page")
    target = urllib.parse.urljoin(url, html.unescape(m.group(1)))
    return dl.download_pdf_checked(target, part, referer=url)


def handle_nuxt(dl: Downloader, entry: Entry, url: str, part: Path):
    """libgen.xyz / libgen.pw / randombook.org (shared Nuxt backend)."""
    parsed = urllib.parse.urlparse(url)
    host = parsed.netloc
    origin = f"{parsed.scheme}://{host}"
    errors: list[str] = []

    links: list[str] = []
    for attempt in range(3):  # endpoint is flaky: 502 / empty / "banned"
        try:
            data = dl.fetch_json(
                f"{origin}/api/download/links-by-id?id={entry.md5}",
                referer=f"{origin}/book/{entry.md5}",
            )
            links = data.get("result", {}).get("links") or []
            if links:
                break
            errors.append("links-by-id returned no links")
        except MirrorError as exc:
            errors.append(str(exc))
        if attempt < 2:
            time.sleep(2 * (attempt + 1))

    for link in links:
        token = urllib.parse.parse_qs(urllib.parse.urlparse(link).query).get("l", [None])[0]
        if not token:
            continue  # annas / sci-hub plain links: handled by their own mirrors
        token_host = urllib.parse.urlparse(link).netloc
        try:
            decrypted = dl.fetch_json(
                f"https://{token_host}/api/decrypt?l={urllib.parse.quote(token, safe='')}",
                method="POST",
                data=b"",
            )
            dl_link = decrypted.get("downloadLink")
            if not dl_link:
                raise MirrorError("decrypt returned no downloadLink")
            target = urllib.parse.urljoin(f"https://{token_host}/", dl_link)
            return dl.download_pdf_checked(target, part, referer=link)
        except Exception as exc:  # try the next token host
            errors.append(f"{token_host}: {exc}")
            part.unlink(missing_ok=True)

    # Last resort within this mirror family: the download endpoint itself.
    for direct_host in dict.fromkeys(
        [host, "libgen.fyi", "libgen.stream", "libgen.download"]
    ):
        try:
            return dl.download_pdf_checked(
                f"https://{direct_host}/api/download?id={entry.md5}",
                part,
                referer=url,
            )
        except MirrorError as exc:
            errors.append(f"{direct_host}/api/download: {exc}")
            part.unlink(missing_ok=True)

    raise MirrorError("; ".join(errors) or "no download links")


def _page_pdf_candidates(page: str, base_url: str) -> list[str]:
    out: list[str] = []
    for href in re.findall(r'''(?:href|src)\s*=\s*["']([^"']+)["']''', page):
        href = html.unescape(href).strip()
        low = href.lower()
        if low.endswith(".pdf") or "/download/" in low or "download" in low:
            full = urllib.parse.urljoin(base_url, href)
            if full not in out:
                out.append(full)
    return out


def handle_scihub(dl: Downloader, entry: Entry, url: str, part: Path):
    # Direct PDF (some DOI links redirect straight to the file)?
    try:
        return dl.download_pdf_checked(url, part)
    except MirrorError:
        part.unlink(missing_ok=True)
    page = dl.fetch_text(url)
    candidates = _page_pdf_candidates(page, url)
    low = page.lower()
    if not candidates and (
        "altcha" in low or "captcha" in low or "robot" in low
    ):
        raise MirrorError("sci-hub bot-check (captcha) page")
    errors = []
    for cand in candidates[:5]:
        try:
            return dl.download_pdf_checked(cand, part, referer=url)
        except MirrorError as exc:
            errors.append(f"{cand[:80]}: {exc}")
            part.unlink(missing_ok=True)
    raise MirrorError("; ".join(errors) or "no PDF link on sci-hub page")


def handle_annas(dl: Downloader, entry: Entry, url: str, part: Path):
    try:
        return dl.download_pdf_checked(url, part)
    except MirrorError:
        part.unlink(missing_ok=True)
    page = dl.fetch_text(url)
    errors = []
    for cand in _page_pdf_candidates(page, url)[:5]:
        try:
            return dl.download_pdf_checked(cand, part, referer=url)
        except MirrorError as exc:
            errors.append(str(exc))
            part.unlink(missing_ok=True)
    raise MirrorError("; ".join(errors) or "no download link on annas page")


def handle_generic(dl: Downloader, entry: Entry, url: str, part: Path):
    return dl.download_pdf_checked(url, part)


def try_mirror(dl: Downloader, entry: Entry, url: str, part: Path):
    parsed = urllib.parse.urlparse(url)
    host = parsed.netloc
    if "ads.php" in url:
        return handle_ads(dl, entry, url, part)
    if "sci-hub" in host:
        return handle_scihub(dl, entry, url, part)
    if "annas-archive" in host or re.search(rf"/md5/{MD5_RE}", parsed.path):
        return handle_annas(dl, entry, url, part)
    if re.search(rf"/book/{MD5_RE}", parsed.path):
        return handle_nuxt(dl, entry, url, part)
    return handle_generic(dl, entry, url, part)


# --------------------------------------------------------------------------
# Manifest (resume support)
# --------------------------------------------------------------------------


def load_manifest(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_manifest(path: Path, manifest: dict) -> None:
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                   encoding="utf-8")
    tmp.replace(path)


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------


def resolve_inputs(positional: list[str], all_pages: bool) -> list[Path]:
    if positional:
        return [Path(p) for p in positional]
    if all_pages:
        pages = sorted(
            SCRIPT_DIR.glob("Library Genesis*.html"),
            key=lambda p: (len(p.name), p.name),  # Genesis.html before Genesis2/3
        )
        return pages or [SCRIPT_DIR / "Library Genesis.html"]
    return [SCRIPT_DIR / "Library Genesis.html"]


def finalize(part: Path, dest_dir: Path, entry: Entry, cd_name: str | None,
             manifest: dict) -> Path:
    """Move a validated .part into place, never clobbering another book."""
    desired = sanitize_filename(cd_name, "") if cd_name else ""
    if not desired or not desired.lower().endswith(".pdf"):
        desired = fallback_filename(entry) if not desired else desired + ".pdf"
    dest = dest_dir / desired

    owned_by_other = any(
        info.get("filename") == desired and md5 != entry.md5
        for md5, info in manifest.items()
    )
    if dest.exists() and (owned_by_other or md5_of_file(dest) != entry.md5):
        stem = dest.stem
        n = 1
        while True:
            candidate = dest_dir / f"{stem} [{entry.md5[:8]}]{'-' + str(n) if n > 1 else ''}.pdf"
            if not candidate.exists():
                dest = candidate
                break
            n += 1
    elif dest.exists() and is_pdf_file(dest):
        # Identical file already there (MD5 matched above): keep it.
        part.unlink(missing_ok=True)
        return dest
    part.replace(dest)
    return dest


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Download PDFs from a saved Library Genesis page, "
                    "trying each entry's mirrors in page order.",
    )
    ap.add_argument("html", nargs="*", help="saved page(s); "
                    "default: Library Genesis.html next to this script")
    ap.add_argument("--all", action="store_true",
                    help="use every 'Library Genesis*.html' next to this script")
    ap.add_argument("-o", "--output-dir", type=Path, default=SCRIPT_DIR,
                    help="where to put PDFs (default: directory of this script)")
    ap.add_argument("--dry-run", action="store_true",
                    help="list entries and mirrors, download nothing")
    ap.add_argument("--limit", type=int, default=None,
                    help="only process the first N entries (smoke test)")
    ap.add_argument("--force", action="store_true",
                    help="re-download even if the manifest says it is done")
    ap.add_argument("--delay", type=float, default=1.0,
                    help="seconds to wait between mirrors/entries (default 1.0)")
    ap.add_argument("--timeout", type=float, default=30.0,
                    help="per-request timeout in seconds (default 30)")
    args = ap.parse_args(argv)

    inputs = resolve_inputs(args.html, args.all)
    entries: list[Entry] = []
    seen: set[str] = set()
    for path in inputs:
        if not path.is_file():
            print(f"error: no such file: {path}", file=sys.stderr)
            return 2
        found = parse_entries(path)
        fresh = [e for e in found if not (e.md5 in seen or seen.add(e.md5))]
        print(f"{path.name}: {len(found)} PDF entries "
              f"({len(fresh)} new)" if fresh else f"{path.name}: {len(found)} PDF entries")
        entries.extend(fresh)

    if args.limit is not None:
        entries = entries[: args.limit]

    if args.dry_run:
        for i, e in enumerate(entries, 1):
            chain = " -> ".join(mirror_label(m) for m in e.mirrors)
            print(f"{i:3}. id={e.file_id or '?'} md5={e.md5[:12]}… "
                  f"{e.downloadname or ''}  [{chain}]")
        print(f"\n{len(entries)} PDFs would be downloaded to {args.output_dir}")
        return 0

    out_dir: Path = args.output_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / MANIFEST_NAME
    manifest = load_manifest(manifest_path)
    dl = Downloader(timeout=args.timeout)

    done = skipped = 0
    failures: list[str] = []

    for idx, entry in enumerate(entries, 1):
        tag = f"[{idx}/{len(entries)}] id={entry.file_id or '?'} {entry.md5[:12]}…"

        recorded = manifest.get(entry.md5)
        if not args.force and recorded:
            dest = out_dir / recorded.get("filename", "")
            if dest.is_file() and is_pdf_file(dest) and md5_of_file(dest) == entry.md5:
                print(f"{tag} already downloaded: {dest.name}")
                skipped += 1
                continue

        part = out_dir / f".{entry.md5}.part"
        candidate: Path | None = None      # valid PDF, wrong MD5 (last resort)
        candidate_name: str | None = None
        placed: Path | None = None
        placed_via = ""

        for m_idx, mirror_url in enumerate(entry.mirrors):
            if args.delay > 0 and (idx > 1 or m_idx > 0):
                time.sleep(args.delay)
            try:
                cd_name, _size = try_mirror(dl, entry, mirror_url, part)
            except MirrorError as exc:
                print(f"{tag} mirror {mirror_label(mirror_url)} failed: {exc}")
                part.unlink(missing_ok=True)
                continue
            except Exception as exc:  # unexpected: still try next mirror
                print(f"{tag} mirror {mirror_label(mirror_url)} error: "
                      f"{type(exc).__name__}: {exc}")
                part.unlink(missing_ok=True)
                continue

            got_md5 = md5_of_file(part)
            if got_md5 == entry.md5:
                placed = finalize(part, out_dir, entry, cd_name, manifest)
                placed_via = mirror_label(mirror_url)
                break
            print(f"{tag} mirror {mirror_label(mirror_url)} served a valid PDF "
                  f"but MD5 mismatch (got {got_md5[:12]}…, want {entry.md5[:12]}…); "
                  f"trying next mirror")
            if candidate is None:
                candidate = out_dir / f".{entry.md5}.alt"
                part.replace(candidate)
                candidate_name = cd_name
            else:
                part.unlink(missing_ok=True)

        if placed is None and candidate is not None:
            print(f"{tag} accepting mismatched-MD5 PDF as last resort")
            placed = finalize(candidate, out_dir, entry, candidate_name, manifest)
            placed_via = "mismatched-MD5 fallback"
            candidate = None
        if candidate is not None:
            candidate.unlink(missing_ok=True)
        part.unlink(missing_ok=True)

        if placed is None:
            failures.append(f"{entry.md5} (id={entry.file_id})")
            print(f"{tag} FAILED on all mirrors")
            continue

        manifest[entry.md5] = {
            "filename": placed.name,
            "mirror": placed_via,
            "size": placed.stat().st_size,
            "md5_verified": md5_of_file(placed) == entry.md5,
            "file_id": entry.file_id,
            "source": entry.source,
        }
        save_manifest(manifest_path, manifest)
        done += 1
        print(f"{tag} OK via {placed_via}: {placed.name} ({placed.stat().st_size} bytes)")

    print(f"\nDone: {done} downloaded, {skipped} already present, "
          f"{len(failures)} failed (of {len(entries)})")
    if failures:
        print("Failed MD5s:")
        for f in failures:
            print(f"  {f}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
