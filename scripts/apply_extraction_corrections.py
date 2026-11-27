#!/usr/bin/env python3
"""Apply reviewed extraction corrections with occurrence-count safeguards."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


DEFAULT_CORRECTIONS = Path("scripts/extraction_corrections.json")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document_id", help="Source stem, such as 2004.04906v3")
    parser.add_argument("source", type=Path, help="Generated text candidate")
    parser.add_argument("destination", type=Path, help="Corrected output path")
    parser.add_argument(
        "--corrections",
        type=Path,
        default=DEFAULT_CORRECTIONS,
        help="JSON correction registry",
    )
    args = parser.parse_args()

    registry = json.loads(args.corrections.read_text(encoding="utf-8"))
    corrections = registry.get(args.document_id)

    if not corrections:
        raise SystemExit(f"No corrections registered for {args.document_id}")

    text = args.source.read_text(encoding="utf-8")

    for correction in corrections:
        old = correction["old"]
        new = correction["new"]
        expected_count = correction["expected_count"]
        actual_count = text.count(old)

        if actual_count != expected_count:
            raise SystemExit(
                f"Refusing to replace {old!r}: expected {expected_count} "
                f"occurrence(s), found {actual_count}"
            )

        text = text.replace(old, new)
        print(f"{old!r} -> {new!r} ({actual_count} occurrence(s))")

    args.destination.parent.mkdir(parents=True, exist_ok=True)
    args.destination.write_text(text, encoding="utf-8")
    print(f"Saved corrected candidate to {args.destination}")


if __name__ == "__main__":
    main()
