#!/usr/bin/env python3
"""Report possible semantic hyphens removed by a cleaned extraction.

This script generates review candidates only. A candidate must be checked against
the rendered PDF before it becomes a correction.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from pypdf import PdfReader


LINE_BREAK_HYPHEN = re.compile(r"(?P<left>\w+)-\n(?P<right>\w+)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="Original PDF to inspect")
    parser.add_argument("candidate", type=Path, help="Cleaned text candidate")
    args = parser.parse_args()

    candidate_text = args.candidate.read_text(encoding="utf-8")
    reader = PdfReader(args.pdf)
    found = 0

    for page_number, page in enumerate(reader.pages, start=1):
        raw_text = page.extract_text() or ""

        for match in LINE_BREAK_HYPHEN.finditer(raw_text):
            left = match.group("left")
            right = match.group("right")
            joined = left + right
            hyphenated = left + "-" + right
            joined_count = candidate_text.count(joined)

            if joined_count:
                found += 1
                print(
                    f"page {page_number:>2}: {joined!r} appears "
                    f"{joined_count} time(s); verify whether source means "
                    f"{hyphenated!r}"
                )

    if not found:
        print("No joined line-break candidates found.")


if __name__ == "__main__":
    main()
