#!/usr/bin/env python3
"""Convert raw PDF, plain-text, and HTML files into cleaned UTF-8 text."""

from __future__ import annotations

import argparse
import html
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path


class _HTMLTextExtractor(HTMLParser):
    """Small standard-library HTML-to-text helper."""

    BLOCK_TAGS = {
        "article", "blockquote", "br", "div", "footer", "h1", "h2", "h3",
        "h4", "h5", "h6", "header", "li", "main", "p", "section", "tr",
    }

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.hidden_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript"}:
            self.hidden_depth += 1
        elif tag in self.BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript"} and self.hidden_depth:
            self.hidden_depth -= 1
        elif tag in self.BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.hidden_depth:
            self.parts.append(data)


def _normalized_edge(line: str) -> str:
    return re.sub(r"\d+", "#", re.sub(r"\s+", " ", line.strip())).casefold()


def _pdf_pages(path: Path) -> list[str]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise SystemExit("PDF input requires: python -m pip install -r requirements.txt") from exc
    # pypdf's default reading order handles the two-column research papers in
    # this corpus more reliably than layout mode, which can interleave columns.
    return [(page.extract_text() or "") for page in PdfReader(path).pages]


def _remove_repeated_page_edges(pages: list[str]) -> list[str]:
    """Remove lines repeated near the top or bottom of most PDF pages."""
    if len(pages) < 3:
        return pages
    edge_counts: Counter[str] = Counter()
    page_lines: list[list[str]] = []
    for page in pages:
        lines = page.splitlines()
        page_lines.append(lines)
        candidates = lines[:3] + lines[-3:]
        edge_counts.update({_normalized_edge(line) for line in candidates if line.strip()})
    threshold = max(3, (len(pages) + 1) // 2)
    repeated = {line for line, count in edge_counts.items() if count >= threshold}
    cleaned_pages: list[str] = []
    for lines in page_lines:
        kept = []
        for index, line in enumerate(lines):
            at_edge = index < 3 or index >= len(lines) - 3
            page_number = at_edge and bool(re.fullmatch(r"\s*(?:page\s+)?\d+(?:\s+of\s+\d+)?\s*", line, re.I))
            if not (at_edge and _normalized_edge(line) in repeated) and not page_number:
                kept.append(line)
        cleaned_pages.append("\n".join(kept))
    return cleaned_pages


def _clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00ad", "")
    text = re.sub(r"(?<=\w)-\n(?=\w)", "", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def _extract(path: Path) -> str:
    suffix = path.suffix.casefold()
    if suffix == ".pdf":
        pages = _remove_repeated_page_edges(_pdf_pages(path))
        return _clean_text("\n\n".join(pages))
    if suffix in {".html", ".htm"}:
        parser = _HTMLTextExtractor()
        parser.feed(path.read_text(encoding="utf-8", errors="replace"))
        return _clean_text(html.unescape("".join(parser.parts)))
    if suffix == ".txt":
        return _clean_text(path.read_text(encoding="utf-8-sig", errors="replace"))
    raise ValueError(f"Unsupported file type: {path.name}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=Path("raw"))
    parser.add_argument("--docs", type=Path, default=Path("docs"))
    args = parser.parse_args()
    args.docs.mkdir(parents=True, exist_ok=True)
    sources = sorted(p for p in args.raw.iterdir() if p.is_file() and not p.name.startswith("."))
    if not sources:
        raise SystemExit(f"No source files found in {args.raw}")
    for source in sources:
        destination = args.docs / f"{source.stem}.txt"
        with destination.open("w", encoding="utf-8", newline="\n") as output:
            output.write(_extract(source))
        print(f"{source} -> {destination}")


if __name__ == "__main__":
    main()
