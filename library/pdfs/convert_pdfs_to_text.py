#!/usr/bin/env python3
"""Convert PDF files to plain text (.txt), keeping the PDF files untouched.

Each input ``name.pdf`` produces ``name.txt`` (same stem, ``.txt`` instead
of ``.pdf``). By default the .txt is written next to its PDF; use
``-o``/``--output-dir`` to write all .txt files into one other directory.
The input PDFs are only read -- never modified or deleted.

Extraction engine: ``--engine auto`` (default) uses the ``pdftotext``
command (poppler-utils, e.g. ``/usr/bin/pdftotext``) when available, and
falls back to PyMuPDF (``import pymupdf``, older ``fitz`` also accepted)
for files pdftotext cannot read -- e.g. a PDF with a broken xref table
that pdftotext rejects but PyMuPDF can still extract. Force exactly one
engine with ``--engine pdftotext|pymupdf`` (no fallback then).

Usage:
    # library/pdfs -- every *.pdf next to this script
    python3 convert_pdfs_to_text.py

    # a specific directory or files; --force overwrites existing .txt files
    python3 convert_pdfs_to_text.py /path/to/pdfs --force
    python3 convert_pdfs_to_text.py paper.pdf "another paper.pdf"

    # all .txt files into one output directory, recursing into subfolders
    python3 convert_pdfs_to_text.py library/pdfs -o library/texts -r

Existing .txt files are skipped unless ``--force`` is given, so re-running
is safe. A PDF that yields no text (e.g. a scanned image) still gets a
.txt file, with a warning on stderr. Exit status is non-zero if any
input failed (or no PDFs were found).
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def _import_pymupdf():
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf  # older PyMuPDF name
    return pymupdf


def extract_with_pymupdf(pdf: Path) -> str:
    pymupdf = _import_pymupdf()
    with pymupdf.open(pdf) as doc:
        if doc.needs_pass:
            raise ValueError("PDF is encrypted / password-protected")
        pages = [page.get_text("text") for page in doc]
    return "\n\f\n".join(pages)


def extract_with_pdftotext(pdf: Path) -> str:
    exe = shutil.which("pdftotext")
    if exe is None:
        raise RuntimeError(
            "pdftotext not found (install poppler-utils, or use "
            "--engine pymupdf)"
        )
    # No -layout: pdftotext's reading order keeps multi-column papers sane.
    result = subprocess.run(
        [exe, str(pdf), "-"],
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"pdftotext failed ({result.returncode}): {detail}")
    return result.stdout.decode("utf-8", errors="replace")


def _pymupdf_available() -> bool:
    try:
        _import_pymupdf()
        return True
    except ImportError:
        return False


def extract_text(pdf: Path, engine: str = "auto") -> str:
    if engine == "pymupdf":
        return extract_with_pymupdf(pdf)
    if engine == "pdftotext":
        return extract_with_pdftotext(pdf)
    # auto: pdftotext first (verified present on this system), PyMuPDF as
    # fallback for PDFs pdftotext fails on or extracts no text from.
    attempts: list[tuple[str, object]] = []
    if shutil.which("pdftotext"):
        attempts.append(("pdftotext", extract_with_pdftotext))
    if _pymupdf_available():
        attempts.append(("pymupdf", extract_with_pymupdf))
    if not attempts:
        raise RuntimeError(
            "no extraction engine available: install poppler-utils "
            "(pdftotext) or PyMuPDF"
        )
    errors: list[str] = []
    empty_text: str | None = None
    for name, fn in attempts:
        try:
            text = fn(pdf)  # type: ignore[operator]
        except Exception as exc:
            errors.append(f"{name}: {exc}")
            continue
        if text.strip():
            if errors:
                print(f"warning: {pdf}: "
                      f"{'; '.join(errors)} (fell back to {name})",
                      file=sys.stderr)
            return text
        empty_text = text
    if empty_text is not None:
        return empty_text
    raise RuntimeError("; ".join(errors) or "extraction failed")


def output_path_for(pdf: Path, output_dir: Path | None = None) -> Path:
    """``name.pdf`` -> ``name.txt`` (same stem; output_dir if given)."""
    return (output_dir or pdf.parent) / (pdf.stem + ".txt")


def collect_pdfs(paths: list[Path], recursive: bool = False) -> list[Path]:
    found: list[Path] = []
    for path in paths:
        if path.is_file():
            if path.suffix.lower() == ".pdf":
                found.append(path)
            else:
                print(f"warning: skipping non-PDF file: {path}", file=sys.stderr)
        elif path.is_dir():
            pattern = "**/*.pdf" if recursive else "*.pdf"
            # *.pdf misses .PDF on case-sensitive filesystems; add both.
            in_dir = list(path.glob(pattern))
            if not recursive:
                in_dir += list(path.glob("*.PDF"))
            else:
                in_dir += list(path.glob("**/*.PDF"))
            found.extend(sorted(in_dir))
        else:
            raise FileNotFoundError(f"no such file or directory: {path}")
    # De-duplicate (same file passed twice / *.pdf + *.PDF overlap), sorted.
    unique = {p.resolve(): p for p in found}
    return [unique[key] for key in sorted(unique)]


def convert_one(
    pdf: Path,
    output_dir: Path | None = None,
    force: bool = False,
    engine: str = "auto",
) -> Path | None:
    """Convert one PDF; return the .txt path, or None if skipped."""
    out = output_path_for(pdf, output_dir)
    if out.exists() and not force:
        return None
    text = extract_text(pdf, engine)
    if not text.strip():
        print(f"warning: no extractable text in {pdf} "
              "(scanned/image PDF? needs OCR)", file=sys.stderr)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Convert PDFs to .txt files (same stem, .txt instead "
                    "of .pdf), keeping the PDFs untouched.")
    ap.add_argument("paths", nargs="*", type=Path,
                    help="PDF files or directories of PDFs "
                         "(default: directory containing this script)")
    ap.add_argument("-o", "--output-dir", type=Path, default=None,
                    help="write .txt files here instead of next to each PDF")
    ap.add_argument("--force", action="store_true",
                    help="overwrite existing .txt files")
    ap.add_argument("-r", "--recursive", action="store_true",
                    help="recurse into subdirectories of given directories")
    ap.add_argument("--engine", choices=["auto", "pymupdf", "pdftotext"],
                    default="auto",
                    help="text extractor; auto = pdftotext first, "
                         "PyMuPDF fallback (default: auto)")
    args = ap.parse_args(argv)

    inputs = args.paths or [Path(__file__).resolve().parent]
    try:
        pdfs = collect_pdfs(inputs, recursive=args.recursive)
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not pdfs:
        print(f"error: no .pdf files found in: "
              f"{', '.join(str(p) for p in inputs)}", file=sys.stderr)
        return 2

    converted = skipped = 0
    failures: list[Path] = []
    for pdf in pdfs:
        try:
            out = convert_one(pdf, args.output_dir, force=args.force,
                              engine=args.engine)
        except Exception as exc:  # keep going with the remaining PDFs
            failures.append(pdf)
            print(f"FAIL {pdf}: {type(exc).__name__}: {exc}", file=sys.stderr)
            continue
        if out is None:
            skipped += 1
            print(f"SKIP {output_path_for(pdf, args.output_dir)} "
                  "(exists; use --force to overwrite)")
        else:
            converted += 1
            print(f"OK   {pdf} -> {out}")

    print(f"\nDone: {converted} converted, {skipped} skipped, "
          f"{len(failures)} failed (of {len(pdfs)})")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
