from pypdf import PdfReader

pdf_path = "raw/2004.04906v3.pdf"

reader = PdfReader(pdf_path)

print("Number of Pages:", len(reader.pages))

first_page = reader.pages[0]

print("Page dimensions:", first_page.mediabox)
print("Page resouces:", first_page.get("/Resources"))

text = first_page.extract_text()

print("\nExtracted text:")
print(text[:1000])

contents = first_page.get_contents()
content_bytes = contents.get_data()

print("\nFirst 1,000 bytes of the content stream:")
print(content_bytes[:1000].decode("latin-1"))
