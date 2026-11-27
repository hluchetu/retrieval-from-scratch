from pathlib import Path

from sophons.documents import Document
from sophons.parsers import TextStructureParser
from sophons.splitters import StructureAwareSplitter


source = Path("docs/2004.04906v3.txt")
text = source.read_text(encoding="utf-8")

document = Document(
    id=source.stem,
    content=text,
    metadata={
        "source": str(source),
        "source_format": "pdf",
        "text_format": "extracted_plain_text",
    },
)

parser = TextStructureParser(
    markdown_headings=False,
    numbered_sections=True,
)

splitter = StructureAwareSplitter(
    parser=parser,
    max_chunk_size=1000,
)

chunks = splitter.split_document(document)

print(f"Document: {source}")
print(f"Chunks: {len(chunks)}")
print()

for chunk in chunks[:10]:
    preview = " ".join(chunk.content.split())

    print(f"ID: {chunk.id}")
    print(f"Index: {chunk.metadata['chunk_index']}")
    print(f"Heading path: {chunk.metadata['heading_path']}")
    print(f"Block types: {chunk.metadata['block_types']}")
    print(f"Lines: {chunk.metadata['start_line']}-{chunk.metadata['end_line']}")
    print(f"Oversized: {chunk.metadata['oversized']}")
    print(f"Characters: {len(chunk.content)}")
    print(f"Preview: {preview[:180]!r}")
    print()
