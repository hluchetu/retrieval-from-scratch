from collections import Counter
from pathlib import Path
import re

from pypdf import PdfReader


source = Path("raw/2004.04906v3.pdf")
reader = PdfReader(source)

edge_counts = Counter()

for page in reader.pages:
    text = page.extract_text() or ""

    lines = []

    for line in text.splitlines():
        stripped_line = line.strip()

        if stripped_line:
            lines.append(stripped_line)

    edge_lines = lines[:3] + lines[-3:]
    for line in edge_lines:
      if re.fullmatch(r"\d+", line):
        print(f"Possible page number: {line}")

    unique_edge_lines = set(edge_lines)

    edge_counts.update(unique_edge_lines)

print("Repeated page-edge lines:\n")

for line, count in edge_counts.most_common():
    if count >= 2:
        print(f"{count:>2} pages: {line}")
