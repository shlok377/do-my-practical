#!/usr/bin/env python3
"""Deterministic PDF and HTML audit check for rendered practical reports."""

from __future__ import annotations

import argparse
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse
from pypdf import PdfReader


class CodeAndImageInspector(HTMLParser):
    """Verify no unescaped HTML tags inside <pre><code> blocks and check <img> targets."""

    def __init__(self, html_dir: Path) -> None:
        super().__init__()
        self.html_dir = html_dir
        self.in_pre = False
        self.in_code = False
        self.unescaped_tags: list[str] = []
        self.missing_images: list[str] = []
        self.image_count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag_lower = tag.lower()
        if tag_lower == "pre":
            self.in_pre = True
            return
        if tag_lower == "code" and self.in_pre:
            self.in_code = True
            return
        if self.in_pre and self.in_code:
            self.unescaped_tags.append(tag)
            return
        if tag_lower == "img":
            self.image_count += 1
            src = dict(attrs).get("src") or ""
            if src.startswith("file://"):
                img_path = Path(unquote(urlparse(src).path))
            else:
                img_path = (self.html_dir / src).resolve()
            if not img_path.is_file() or img_path.stat().st_size == 0:
                self.missing_images.append(src)

    def handle_endtag(self, tag: str) -> None:
        tag_lower = tag.lower()
        if tag_lower == "code" and self.in_code:
            self.in_code = False
        elif tag_lower == "pre" and self.in_pre:
            self.in_pre = False


def audit(pdf_path: Path, html_path: Path | None, expected: list[str], min_pages: int) -> list[str]:
    errors: list[str] = []

    if not pdf_path.is_file() or pdf_path.stat().st_size == 0:
        return [f"PDF missing or empty: {pdf_path}"]

    try:
        reader = PdfReader(str(pdf_path))
    except Exception as exc:
        return [f"Failed to open PDF with pypdf: {exc}"]

    num_pages = len(reader.pages)
    if num_pages < min_pages:
        errors.append(f"Expected >= {min_pages} pages, found {num_pages}")

    all_text_parts = [(page.extract_text() or "") for page in reader.pages]
    full_text = "\n".join(all_text_parts)
    if len("".join(full_text.split())) < 20:
        errors.append("Extracted PDF text is empty or unexpectedly short (< 20 non-space chars)")

    for needle in expected:
        if needle not in full_text:
            errors.append(f"Expected substring not found in PDF text: {needle!r}")

    if html_path:
        if not html_path.is_file():
            errors.append(f"HTML audit file not found: {html_path}")
        else:
            inspector = CodeAndImageInspector(html_path.parent)
            inspector.feed(html_path.read_text(encoding="utf-8"))
            if inspector.unescaped_tags:
                errors.append(
                    f"Unescaped HTML tags found inside <pre><code>: {inspector.unescaped_tags}"
                )
            if inspector.missing_images:
                errors.append(f"Missing or empty <img> files: {inspector.missing_images}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit rendered practical PDF and optional HTML.")
    parser.add_argument("--pdf", required=True, help="Path to rendered PDF.")
    parser.add_argument("--html", help="Optional path to rendered HTML.")
    parser.add_argument("--expect", action="append", default=[], help="Expected substring in PDF text.")
    parser.add_argument("--min-pages", type=int, default=1)
    args = parser.parse_args()

    errors = audit(
        pdf_path=Path(args.pdf),
        html_path=Path(args.html) if args.html else None,
        expected=args.expect,
        min_pages=args.min_pages,
    )
    if errors:
        print("AUDIT FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"AUDIT PASSED: {args.pdf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
