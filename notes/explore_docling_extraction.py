from pathlib import Path

from docling.document_converter import DocumentConverter


source = Path("raw/2004.04906v3.pdf")
destination = Path("work/docling-comparison/2004.04906v3.txt")

destination.parent.mkdir(parents=True, exist_ok=True)

converter = DocumentConverter()

result = converter.convert(source)

document = result.document

text = document.export_to_text()

destination.write_text(text, encoding="utf-8")

print(f"Saved Docling output to {destination}")
print(f"Extracted {len(text)} characters")
