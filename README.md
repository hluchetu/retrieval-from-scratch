# Retrieval from Scratch

First-principles implementations and controlled evaluation of modern document retrieval techniques.

## Overview

**Retrieval from Scratch** is a reference implementation and empirical study of document retrieval systems. The project isolates the core components of a retrieval pipeline—document normalization, segmentation, lexical scoring, dense retrieval, score fusion, and approximate nearest-neighbor search—and implements each mechanism directly in Python. The objective is to make algorithmic behavior, computational trade-offs, and evaluation outcomes observable without relying on retrieval frameworks or managed vector databases.

## Design principles

- Implement retrieval algorithms directly rather than delegate them to a framework.
- Keep corpus preparation, indexing, retrieval, and evaluation independently inspectable.
- Preserve source wording so exact-term behavior can be evaluated reliably.
- Compare approaches using a fixed corpus and reproducible query set.
- Record failure modes and limitations alongside aggregate results.

## Scope

The planned system covers document normalization, chunking, BM25, dense vector search, hybrid retrieval, and HNSW indexing. Standard libraries may be used for peripheral operations such as PDF extraction; the retrieval mechanisms themselves are implemented within this repository.

Out of scope are LangChain, LlamaIndex, managed vector databases, and production serving infrastructure.

## Repository structure

```text
raw/                  Original source documents, kept unchanged
docs/                 Normalized UTF-8 text, one file per source
eval/queries.json     Retrieval evaluation queries and expected evidence
src/chunking.py       Document segmentation interface and implementation
src/bm25.py           BM25 scoring and ranking interface and implementation
scripts/prepare_docs.py
                      Corpus extraction and normalization
notes/                Experimental notes and analysis
```

## Evaluation protocol

Each evaluation query identifies an expected source document and an exact text fragment that a relevant result should contain. Retrieval methods will be compared on a fixed query set using relevance quality, query latency, index construction cost, and memory usage where applicable. Evaluation criteria and measurement procedures will be documented before experimental results are added.

## Experimental roadmap

- [ ] Prepare and audit the document corpus
- [ ] Establish the evaluation query set
- [ ] Implement and evaluate BM25
- [ ] Run a controlled chunking study
- [ ] Implement and evaluate dense vector search
- [ ] Evaluate hybrid score fusion
- [ ] Implement and evaluate HNSW search
- [ ] Analyze retrieval and extraction failures

## Results

| Stage | Quality | Latency | Memory/index cost | Key observations |
|---|---:|---:|---:|---|
| BM25 | | | | |
| Vector search | | | | |
| Chunking study | | | | |
| Hybrid | | | | |
| HNSW | | | | |
| PDF extraction | | | | |

## Corpus preparation

Requires Python 3.11 or later. Place original `.pdf`, `.txt`, or `.html`/`.htm` files in `raw/`, then run:

```bash
python -m pip install -r requirements.txt
python scripts/prepare_docs.py
```

Original files are never modified. Prepared UTF-8 documents are written to `docs/`; extraction quality and known defects are recorded in `docs/MANIFEST.md`.
