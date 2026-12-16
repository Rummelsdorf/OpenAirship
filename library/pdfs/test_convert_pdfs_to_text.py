#!/usr/bin/env python3
"""Tests for convert_pdfs_to_text.py.

Run with:  python3 -m unittest test_convert_pdfs_to_text -v
       or: python3 test_convert_pdfs_to_text.py
"""

from __future__ import annotations

import hashlib
import shutil
import tempfile
import unittest
from pathlib import Path

import convert_pdfs_to_text as conv

try:
    import pymupdf
except ImportError:  # pragma: no cover
    pymupdf = None


def make_pdf(path: Path, text: str = "Hello airship world") -> Path:
    """Create a real one-page PDF containing *text* (test fixture only)."""
    if pymupdf is None:
        raise unittest.SkipTest("PyMuPDF not installed to build fixture PDFs")
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), text)
    doc.save(path)
    doc.close()
    return path


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@unittest.skipUnless(pymupdf is not None, "PyMuPDF not installed")
class ConvertPdfsToTextTest(unittest.TestCase):
    def test_converts_pdf_to_txt_with_same_stem_and_keeps_pdf(self):
        with tempfile.TemporaryDirectory() as td:
            pdf = make_pdf(Path(td) / "paper.pdf")
            before = digest(pdf)

            rc = conv.main([str(Path(td))])

            txt = Path(td) / "paper.txt"
            self.assertEqual(rc, 0)
            self.assertTrue(txt.is_file())
            self.assertIn("Hello airship world", txt.read_text(encoding="utf-8"))
            self.assertTrue(pdf.is_file(), "PDF must not be deleted")
            self.assertEqual(digest(pdf), before, "PDF must not be modified")

    def test_output_name_replaces_only_pdf_suffix(self):
        with tempfile.TemporaryDirectory() as td:
            pdf = make_pdf(Path(td) / "my paper (v1).PDF")
            conv.main([str(pdf), "--force"])
            self.assertTrue((Path(td) / "my paper (v1).txt").is_file())

    def test_existing_txt_is_skipped_unless_forced(self):
        with tempfile.TemporaryDirectory() as td:
            pdf = make_pdf(Path(td) / "paper.pdf")
            txt = Path(td) / "paper.txt"
            txt.write_text("previous conversion", encoding="utf-8")

            self.assertEqual(conv.main([str(Path(td))]), 0)
            self.assertEqual(txt.read_text(encoding="utf-8"), "previous conversion")

            self.assertEqual(conv.main([str(Path(td)), "--force"]), 0)
            self.assertIn("Hello airship world", txt.read_text(encoding="utf-8"))

    def test_output_dir_option(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "src"
            dst = Path(td) / "out"
            src.mkdir()
            make_pdf(src / "paper.pdf")

            self.assertEqual(conv.main([str(src), "-o", str(dst)]), 0)

            self.assertTrue((dst / "paper.txt").is_file())
            self.assertFalse((src / "paper.txt").exists())
            self.assertTrue((src / "paper.pdf").is_file())

    @unittest.skipUnless(shutil.which("pdftotext"), "pdftotext not installed")
    def test_pdftotext_engine_explicitly(self):
        with tempfile.TemporaryDirectory() as td:
            pdf = make_pdf(Path(td) / "paper.pdf")

            rc = conv.main([str(pdf), "--engine", "pdftotext"])

            self.assertEqual(rc, 0)
            self.assertIn("Hello airship world",
                          (Path(td) / "paper.txt").read_text(encoding="utf-8"))

    def test_corrupt_pdf_fails_but_others_continue(self):
        with tempfile.TemporaryDirectory() as td:
            make_pdf(Path(td) / "good.pdf")
            (Path(td) / "bad.pdf").write_bytes(b"not a pdf")

            rc = conv.main([str(Path(td))])

            self.assertNotEqual(rc, 0)
            self.assertTrue((Path(td) / "good.txt").is_file())


if __name__ == "__main__":
    unittest.main()
