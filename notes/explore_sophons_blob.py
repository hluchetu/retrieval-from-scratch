from pathlib import Path

from sophons.parsers import Blob, clean
from sophons.parsers.docling import DoclingParser


pdf_path = Path("raw/2004.04906v3.pdf")

blob = Blob.from_path(pdf_path)

parser = DoclingParser(
    ocr=False,
    tables=True,
)

parsed = parser.parse(blob)
parsed.validate()

print("Parser used:", parsed.parser)
print("Extracted characters:", len(parsed.text))
print("Number of elements:", len(parsed.elements))
print("First 500 characters:")
print(parsed.text[:500])

parsed.validate()
cleaned = clean(parsed)
