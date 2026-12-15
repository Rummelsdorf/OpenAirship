#!/usr/bin/env python3
"""Download harvested research assets listed in research/assets.jsonl.

Owner policy (2026-12-13): download every harvested asset for
DMCA-compliant personal/research use. Downloads go to the gitignored
research/assets-local/<week>/ — never commit these binaries; the
rights_status in assets.jsonl still governs embedding/committing.

Usage:
    python3 research/tools/fetch_assets.py                 # all assets
    python3 research/tools/fetch_assets.py --week 2026-W50 # one week
    python3 research/tools/fetch_assets.py --dry-run       # list only
    python3 research/tools/fetch_assets.py --force         # re-download

Except for --dry-run and skipped video/platform links (never ripped —
recorded as skipped-link-only), each run writes a
download-log-<UTC>.json under assets-local/ (in the week directory when
--week is given, else assets-local/misc/) with sha256, byte size, and
image dimensions for downloaded/skipped-existing files (parsed from file
headers; Pillow used only as an optional fallback if importable).
Exit 0 = all ok/skipped, 1 = any failure (including bad manifest lines).
Standard library only — no pip installs needed.
"""

import argparse
import hashlib
import http.client
import json
import mimetypes
import re
import struct
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST = REPO_ROOT / "research" / "assets.jsonl"
OUT_BASE = REPO_ROOT / "research" / "assets-local"
USER_AGENT = "OpenAirshipResearchAssetFetch/1.0 (personal research; local-only)"
SAFE_ID = re.compile(r"[^A-Za-z0-9._-]+")


def image_dimensions(data: bytes):
    """Return [width, height] for PNG/JPEG/GIF headers, else via Pillow, else None."""
    dims = None
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        dims = list(struct.unpack(">II", data[16:24]))
    elif data[:6] in (b"GIF87a", b"GIF89a") and len(data) >= 10:
        dims = list(struct.unpack("<HH", data[6:10]))
    elif data[:2] == b"\xff\xd8":  # JPEG: scan markers for a start-of-frame
        i, n = 2, len(data)
        while i + 9 < n:
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker == 0x01:  # TEM: standalone marker, no length field
                i += 2
                continue
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                dims = [w, h]
                break
            if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            seglen = struct.unpack(">H", data[i + 2 : i + 4])[0]
            i += 2 + seglen
    if dims is None:
        try:
            from PIL import Image  # optional fallback only

            with Image.open(BytesIO(data)) as im:
                dims = list(im.size)
        except Exception:
            dims = None
    return dims


def suffix_for(url: str, content_type: str | None) -> str:
    path = url.split("?")[0].split("#")[0]
    suffix = Path(path).suffix.lower()
    if suffix and len(suffix) <= 5 and re.fullmatch(r"\.[a-z0-9]+", suffix):
        return suffix
    guessed = mimetypes.guess_extension((content_type or "").split(";")[0].strip())
    return guessed or ".bin"


def display_path(p: Path) -> str:
    """Path relative to repo root when possible, else absolute (custom --out-base)."""
    try:
        return str(p.resolve().relative_to(REPO_ROOT))
    except ValueError:
        return str(p)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--week", help="only download assets for this ISO week, e.g. 2026-W50")
    ap.add_argument("--manifest", default=str(MANIFEST), help="assets.jsonl path")
    ap.add_argument("--out-base", default=str(OUT_BASE), help="download root (gitignored assets-local)")
    ap.add_argument("--dry-run", action="store_true", help="list what would be downloaded, fetch nothing")
    ap.add_argument("--force", action="store_true", help="re-download even if file exists")
    args = ap.parse_args()

    manifest = Path(args.manifest)
    out_base = Path(args.out_base)
    entries, failures = [], 0
    try:
        lines = manifest.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        print(f"ERROR cannot read manifest {manifest}: {exc}", file=sys.stderr)
        return 1
    for lineno, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError("row is not a JSON object")
        except (json.JSONDecodeError, ValueError) as exc:
            failures += 1
            print(f"WARNING manifest line {lineno}: invalid ({exc}); skipped", file=sys.stderr)
            continue
        if args.week and row.get("week") != args.week:
            continue
        entries.append(row)

    results = []
    for row in entries:
        asset_id = SAFE_ID.sub("-", str(row.get("asset_id") or "unknown"))
        week = SAFE_ID.sub("-", str(row.get("week") or "misc"))
        if week in (".", "..", ""):  # SAFE_ID keeps dots; block dir escape
            week = "misc"
        url = row.get("asset_url") if isinstance(row.get("asset_url"), str) else ""
        rec = {"asset_id": asset_id, "week": week, "asset_url": url}

        if row.get("type") == "video" or not url.startswith(("http://", "https://")):
            rec.update(status="skipped-link-only", reason="video platform link or no http(s) asset_url")
            results.append(rec)
            print(f"SKIP {asset_id}: {rec['reason']}")
            continue

        dest_dir = out_base / week
        try:
            dest_dir.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            failures += 1
            rec.update(status="failed", error=f"mkdir {dest_dir}: {exc}")
            results.append(rec)
            print(f"FAIL {asset_id}: {exc}", file=sys.stderr)
            continue

        existing = [p for p in dest_dir.glob(asset_id + ".*") if p.is_file() and p.stat().st_size > 0]
        existing.sort(key=lambda p: p.stat().st_size, reverse=True)

        if args.dry_run:
            if existing and not args.force:
                rec.update(status="dry-run-existing", would_use=str(existing[0]))
            else:
                rec.update(status="dry-run", would_download_to=str(dest_dir / (asset_id + ".*")))
            results.append(rec)
            print(f"DRY-RUN {asset_id}: {url}")
            continue

        if existing and not args.force:
            dest = existing[0]
            try:
                data = dest.read_bytes()
            except OSError as exc:
                failures += 1
                rec.update(status="failed", error=f"read existing {dest}: {exc}")
                results.append(rec)
                print(f"FAIL {asset_id}: {exc}", file=sys.stderr)
                continue
            rec.update(status="skipped-existing", content_type=None)
            rec.update(
                local_path=display_path(dest),
                bytes=len(data),
                sha256=hashlib.sha256(data).hexdigest(),
                dimensions=image_dimensions(data),
            )
            results.append(rec)
            print(f"SKIP-EXISTS {asset_id}: {dest} ({len(data)} bytes)")
            continue

        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=60) as resp:  # noqa: S310 (own manifest URLs)
                content_type = resp.headers.get_content_type()
                data = resp.read()
        except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException, ValueError) as exc:
            failures += 1
            rec.update(status="failed", error=f"{type(exc).__name__}: {exc}")
            results.append(rec)
            print(f"FAIL {asset_id}: {exc}", file=sys.stderr)
            continue

        if not data or content_type == "text/html":
            failures += 1
            rec.update(
                status="failed",
                error=f"empty or HTML response (content_type={content_type!r}); likely error page, not an asset",
            )
            results.append(rec)
            print(f"FAIL {asset_id}: empty/HTML response", file=sys.stderr)
            continue

        dest = dest_dir / (asset_id + suffix_for(url, content_type))
        try:
            tmp = dest.with_name(dest.name + ".part")
            tmp.write_bytes(data)
            tmp.replace(dest)  # atomic on same filesystem; no partial-file skips
            for stale in dest_dir.glob(asset_id + ".*"):  # drop old-suffix variants on --force
                if stale != dest and stale.is_file():
                    stale.unlink()
        except OSError as exc:
            failures += 1
            rec.update(status="failed", error=f"write {dest}: {exc}")
            results.append(rec)
            print(f"FAIL {asset_id}: {exc}", file=sys.stderr)
            continue
        rec.update(status="downloaded")
        rec.update(
            local_path=display_path(dest),
            bytes=len(data),
            sha256=hashlib.sha256(data).hexdigest(),
            dimensions=image_dimensions(data),
            content_type=content_type,
        )
        results.append(rec)
        print(f"OK {asset_id}: {dest} ({len(data)} bytes)")

    if not args.dry_run:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        log_week = SAFE_ID.sub("-", args.week) if args.week else "misc"
        log_dir = out_base / (log_week if log_week not in (".", "..", "") else "misc")
        try:
            log_dir.mkdir(parents=True, exist_ok=True)
            log_path = log_dir / f"download-log-{stamp}.json"
            log_path.write_text(
                json.dumps(
                    {"run_at": datetime.now(timezone.utc).isoformat(), "week_filter": args.week, "results": results},
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            print(f"Log written: {log_path}")
        except OSError as exc:
            failures += 1
            print(f"WARNING could not write download log: {exc}", file=sys.stderr)

    downloaded = sum(r["status"] == "downloaded" for r in results)
    print(f"Done: {len(results)} assets, {downloaded} downloaded, {failures} failed.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
