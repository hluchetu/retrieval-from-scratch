from pathlib import Path

from pypdf import PdfReader

def extract_pdf(source:Path)-> str:
    reader = PdfReader(source)
    extracted_pages = []

    for page_number, page in enumerate(reader.pages,start = 1):
        text = page.extract_text()

        if text is None:
            text = ""


        extracted_pages.append(text)

        print(
            f"Page {page_number}:"
            f"{len(text)} characters extracted"
        )

        return "\n\f\n".join(extracted_pages)

source = Path("raw/2004.04906v3.pdf")
destination = Path("notes/dpr_pypdf_extraction_sample.txt")

document_text = extract_pdf(source)

destination.write_text(document_text, encoding="utf-8")

print(f"\nSaved {len(document_text)} characters to {destination}")
