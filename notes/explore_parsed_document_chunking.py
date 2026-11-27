import json
from pathlib import Path

from sophons.parsers import ParsedDocument
from sophons.splitters import StructureAwareSplitter


corpus_run = Path(
    "work/corpus-runs/corpus-v4-evidence-repaired/corpus.json"
)
target_source = "raw/2004.04906v3.pdf"

corpus = json.loads(corpus_run.read_text(encoding="utf-8"))

source_record = next(
    record
    for record in corpus["sources"]
    if record["source"] == target_source
)

if source_record["status"] != "accepted":
    raise ValueError(
        f"{target_source} is not accepted: "
        f"{source_record['status']}"
    )

artifact_directory = Path(source_record["artifact"])
document_path = artifact_directory / "selected" / "document.json"

document_data = json.loads(
    document_path.read_text(encoding="utf-8")
)

parsed = ParsedDocument.from_dict(document_data)

splitter = StructureAwareSplitter(
    max_chunk_size=1000,
)

chunks = splitter.split_parsed(
    parsed,
    id=Path(target_source).stem,
)

print(f"Source: {parsed.source}")
print(f"Parser: {parsed.parser}")
print(f"Elements: {len(parsed.elements)}")
print(f"Chunks: {len(chunks)}")
print()

for chunk in chunks[:10]:
    preview = " ".join(chunk.content.split())

    print(f"ID: {chunk.id}")
    print(f"Index: {chunk.metadata['chunk_index']}")
    print(f"Heading path: {chunk.metadata['heading_path']}")
    print(f"Element types: {chunk.metadata['block_types']}")
    print(f"Element IDs: {chunk.metadata['element_ids']}")
    print(f"Pages: {chunk.metadata.get('pages', [])}")
    print(
        f"Offsets: "
        f"{chunk.metadata['start']}-"
        f"{chunk.metadata['end']}"
    )
    print(f"Oversized: {chunk.metadata['oversized']}")
    print(f"Characters: {len(chunk.content)}")
    print(f"Preview: {preview[:180]!r}")
    print()
