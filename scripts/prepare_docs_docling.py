#!/usr/bin/env python3
"""Create Docling text candidates without replacing the current corpus."""

from __future__ import annotations

from pathlib import Path
from time import perf_counter

from docling.document_converter import DocumentConverter


RAW_DIR = Path("raw")
OUTPUT_DIR = Path("work/docling-comparison")


def main() -> None:
    sources = sorted(RAW_DIR.glob("*.pdf"))

    if not sources:
        raise SystemExit(f"No PDF files found in {RAW_DIR}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Reuse one converter so its models are loaded only once.
    converter = DocumentConverter()

    print(f"Found {len(sources)} PDFs")

    for position, source in enumerate(sources, start=1):
        destination = OUTPUT_DIR / f"{source.stem}.txt"
        started = perf_counter()

        print(f"[{position}/{len(sources)}] Converting {source.name}...")

        result = converter.convert(source)
        text = result.document.export_to_text()
        destination.write_text(text, encoding="utf-8")

        elapsed = perf_counter() - started
        print(
            f"    Saved {destination} "
            f"({len(text):,} characters, {elapsed:.1f} seconds)"
        )


if __name__ == "__main__":
    main()
