"""read.py: turn any input file into plain text an extractor can read.

Supports .html (web pages), .pdf (brochures) and .txt. Everything downstream
only ever sees text, so adding a new format means adding one branch here.
"""

import html as htmllib
import re
from pathlib import Path


def html_to_text(page: str) -> str:
    """Keep only what a person would see: drop scripts, styles and tags."""
    page = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S | re.I)
    bits = (re.sub(r"\s+", " ", htmllib.unescape(b)).strip() for b in re.split(r"<[^>]+>", page))
    return "\n".join(b for b in bits if b)


def pdf_to_text(path: Path) -> str:
    from pypdf import PdfReader          # imported here so .txt/.html work without it
    return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)


def read_any(path) -> str:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return pdf_to_text(path)
    text = path.read_text(errors="ignore")
    return html_to_text(text) if suffix in (".html", ".htm") else text
