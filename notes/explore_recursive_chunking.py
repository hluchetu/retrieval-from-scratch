from sophons.splitters import RecursiveCharacterSplitter

text = (
    "BM25 is a sparse retrieval function. "
    "It uses term frequency when calculating relevance. "
    "Document length also affects the final score."
)

splitter = RecursiveCharacterSplitter(
    chunk_size = 70,
    chunk_overlap = 0,
)

chunks = splitter.split_text(text)

for index,chunk in enumerate(chunks):
    print(f"CHUNK {index}")
    print(repr(chunk))
    print(f"Length: {len(chunk)}")
    print()
