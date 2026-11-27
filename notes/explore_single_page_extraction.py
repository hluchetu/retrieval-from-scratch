from pathlib import Path

from pypdf import PdfReader


source = Path("raw/2004.04906v3.pdf")
destination = Path("notes/dpr_page_1_extraction_sample.txt")

reader = PdfReader(source)
first_page = reader.pages[0]

text = first_page.extract_text()

destination.write_text(text,encoding = "utf-8")

print(f"Extracted {len(text)} characters")
print(f"Saved to {destination}")
