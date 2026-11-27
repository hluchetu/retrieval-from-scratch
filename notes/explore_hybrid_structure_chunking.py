"""Compare element-preserving and hybrid chunking on an accepted artifact."""

import json
from pathlib import Path

from sophons.parsers import ParsedDocument
from sophons.splitters import HybridStructureSplitter, StructureAwareSplitter


CORPUS_RUN = Path("work/corpus-runs/corpus-v4-evidence-repaired/corpus.json")
TARGET_SOURCE = "raw/2004.04906v3.pdf"
MAX_CHUNK_SIZE = 1000


def load_parsed_document() -> ParsedDocument:
    """Load the selected structured extraction recorded by the corpus run."""
    corpus = json.loads(CORPUS_RUN.read_text(encoding="utf-8"))
    record = next(item for item in corpus["sources"] if item["source"] == TARGET_SOURCE)
    if record["status"] != "accepted":
        raise ValueError(f"{TARGET_SOURCE} is not accepted: {record['status']}")
    document_path = Path(record["artifact"]) / "selected" / "document.json"
    return ParsedDocument.from_dict(json.loads(document_path.read_text(encoding="utf-8")))


def summarize(label: str, chunks: list) -> None:
    """Print the boundary behaviours relevant to this comparison."""
    print(label)
    print(f"  Chunks: {len(chunks)}")
    print(f"  Oversized: {sum(chunk.metadata['oversized'] for chunk in chunks)}")
    print(
        "  Heading only: "
        f"{sum(set(chunk.metadata['block_types']) == {'heading'} for chunk in chunks)}"
    )
    print(
        "  Footnote only: "
        f"{sum(set(chunk.metadata['block_types']) == {'footnote'} for chunk in chunks)}"
    )
    print(f"  Maximum characters: {max(len(chunk.content) for chunk in chunks)}")
    print(f"  Chunks with footnote metadata: {sum('footnotes' in chunk.metadata for chunk in chunks)}")
    print()


parsed = load_parsed_document()
parent_id = Path(TARGET_SOURCE).stem

structure_chunks = StructureAwareSplitter(
    max_chunk_size=MAX_CHUNK_SIZE,
).split_parsed(parsed, id=parent_id)

hybrid_chunks = HybridStructureSplitter(
    max_chunk_size=MAX_CHUNK_SIZE,
).split_parsed(parsed, id=parent_id)

summarize("Structure-aware baseline", structure_chunks)
summarize("Hybrid structure splitter", hybrid_chunks)

for chunk in hybrid_chunks:
    if chunk.metadata["oversized"]:
        print("Protected oversized chunk")
        print(f"  ID: {chunk.id}")
        print(f"  Types: {chunk.metadata['block_types']}")
        print(f"  Characters: {len(chunk.content)}")
