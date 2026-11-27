from pathlib import Path

from sophons.documents import Document
from sophons.parsers import TextStructureParser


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


def parser_for(document: Document) -> TextStructureParser:
    """Select text-structure rules from the document's known provenance."""
    text_format = document.metadata.get("text_format")

    if text_format == "markdown":
        return TextStructureParser(
            markdown_headings=True,
            numbered_sections=False,
        )

    if text_format == "extracted_plain_text":
        return TextStructureParser(
            markdown_headings=False,
            numbered_sections=True,
        )

    return TextStructureParser(
        markdown_headings=False,
        numbered_sections=False,
    )


parser = parser_for(document)
blocks = parser.parse(document)

print(f"Document: {source}")
print(f"Characters: {len(text)}")
print(f"Blocks: {len(blocks)}")
print()

for index, block in enumerate(blocks):
    preview = " ".join(block.content.split())

    print(f"BLOCK {index}")
    print(f"Kind: {block.kind}")
    print(f"Heading path: {block.heading_path}")
    print(f"Lines: {block.start_line}-{block.end_line}")
    print(f"Preview: {preview[:150]!r}")
    print()
