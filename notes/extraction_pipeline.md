# Understanding the extraction pipeline

## What are we building?

The retrieval engine cannot search a PDF directly. A PDF is a collection of
fonts, positioned text objects, images, drawing commands, and page resources.
Before retrieval begins, we must convert each source file into trustworthy text
with enough structure and provenance to explain where that text came from.

The extraction pipeline is therefore responsible for this transformation:

```text
original document bytes
        ↓
structured, quality-checked text
        ↓
accepted corpus document or quarantined evidence
```

This stage does not implement BM25, embeddings, chunking, or retrieval.

## The complete flow

```text
Source PDF
   ↓
Blob
   ↓
ExtractionPipeline
   ├── DoclingParser
   ├── PyPDFParser
   └── OCRParser
   ↓
ParsedDocument
   ↓
Cleaners
   ↓
Quality evaluator
   ├── PASS → accept
   ├── WARN → try another extractor
   └── FAIL → try another extractor
   ↓
Cross-extractor comparison
   ↓
Evidence-backed repair, when justified
   ↓
Quality reevaluation
   ├── PASS → accepted artifact
   └── unresolved → quarantined artifact
```

## 1. Blob: the extraction input

`Blob` packages the original document before parsing:

```python
blob = Blob.from_path("raw/2004.04906v3.pdf")
```

It contains:

```text
data        original bytes
mime_type   application/pdf
source      where the bytes came from
metadata    caller-provided information
checksum    SHA-256 identity of the exact bytes
```

Parsers receive a `Blob`, not a path. This means the parser does not care whether
the bytes came from disk, an HTTP upload, S3, or a database.

## 2. Parsers: different extraction strategies

Sophons currently has three relevant PDF strategies.

### DoclingParser

Docling performs layout-aware extraction. It attempts to identify:

- reading order;
- headings;
- paragraphs;
- lists;
- captions and footnotes;
- page headers and footers;
- tables, rows, and cells.

It is slower and heavier because it loads trained model weights. Those weights
are learned numerical parameters used for inference; Docling is not training a
model when we run it.

### PyPDFParser

pypdf reads text objects already embedded in the PDF. It is fast and useful as
an independent baseline, but it does not reliably reconstruct layout, tables,
or multi-column reading order.

### OCRParser

OCR renders pages as images and recognizes visible text. Sophons uses it when a
PDF page has no usable text layer. OCR output is marked as unreviewed because
recognition errors are always possible.

## 3. ParsedDocument: one text source plus annotations

Every parser must return the same normalized type:

```python
ParsedDocument(
    text="...",
    elements=(...),
    parser="docling",
    source="raw/paper.pdf",
    checksum="...",
)
```

`ParsedDocument.text` is the single textual source of truth.

An `Element` describes a span inside that text:

```python
Element(
    kind="heading",
    start=120,
    end=154,
    page_index=2,
    method="layout",
)
```

The element's wording is obtained with:

```python
parsed.text[element.start:element.end]
```

This avoids maintaining two copies of the wording. Elements supply meaning,
page provenance, hierarchy, extraction method, and quality flags.

## 4. Cleaners: annotate without rewriting

Cleaners operate after parsing. They identify structures such as:

- repeated page headers and footers;
- page numbers;
- table-of-contents entries;
- numbered clauses;
- sentences interrupted by page boundaries.

The central invariant is:

```python
parsed.text == clean(parsed).text
```

Cleaners modify or replace element annotations, not the extracted wording. This
keeps offsets and citations stable.

## 5. Why parser success is not quality success

A parser can finish without raising an exception and still return damaged text.

We observed Docling output such as:

```text
softwareengineering
harnessenvironment
runtimesubstituting
```

We observed pypdf output containing NUL and other control characters in a
formula. Both parsers technically succeeded, but neither result should have
been accepted silently.

The quality evaluator checks measurable signals including:

- empty text;
- control and replacement characters;
- very low text density;
- suspicious long alphabetic tokens;
- empty pages;
- unresolved layout;
- unreviewed OCR;
- parser warnings;
- localized table limitations.

It returns one of three verdicts:

```text
PASS   no blocking issue was detected
WARN   uncertainty requires another extractor or review
FAIL   deterministic corruption was detected
```

A pass does not prove perfection. It means the checks we defined found no
blocking issue.

## 6. Document-wide versus localized problems

Not every warning should reject a complete document.

Document-wide or blocking problems include:

- control-character corruption;
- missing or nearly empty text;
- suspicious joined words;
- degraded reading-order analysis;
- unresolved overall layout.

Localized, non-blocking limitations include a few tables whose merged cells
could not be reconstructed. The prose may still be reliable for retrieval, so
the limitation remains recorded without quarantining the entire document.

## 7. Cross-extractor corroboration

A long token is not automatically an error. For example:

```text
Christodoulopoulos
Hochschulbibliothek
polylogarithmically
keepPrunedConnections
```

These look suspicious because they are long, but pypdf produced the same exact
tokens. Independent agreement gives us evidence that they are legitimate.

```text
Docling token
      ↓
Does another extractor produce the exact same complete token?
      ├── yes → clear this specific warning
      └── no  → keep it unresolved
```

Corroboration does not claim that the entire document is correct. It only
resolves the specific token-level uncertainty.

## 8. Evidence-backed hyphen repair

When Docling produced:

```text
representationfocused
```

pypdf produced:

```text
representation-focused
```

The repair stage requires both the hyphenated form and matching neighboring
words. It then records an explicit proposal:

```json
{
  "original": "representationfocused",
  "replacement": "representation-focused",
  "evidence_parser": "pypdf",
  "rule": "cross-extractor-hyphen-recovery-v1"
}
```

Applying the repair creates a new `ParsedDocument`. The original parser output
remains unchanged. Every element offset is shifted so it still points to the
correct text, and the repaired document is validated and evaluated again.

Repairs are not based on a document-specific correction dictionary. They are
derived from independent extraction evidence for the current source bytes.

## 9. Accepted and quarantined artifacts

Every run stores:

```text
manifest.json
selected/
    text.txt
    document.json
    quality.json
attempts/
    00-docling/
    01-pypdf/
    02-ocr/
```

When a repair occurs, the attempt also stores:

```text
repaired_text.txt
repaired_document.json
repairs.json
```

Artifacts are immutable and grouped by the checksum of the original file. This
makes the extraction decision reproducible and auditable.

## 10. Current corpus result

The latest run is `corpus-v4-evidence-repaired`:

```text
Accepted:           8
Quarantined:        1
Operational errors: 0
```

The HNSW paper remains quarantined. Its missing hyphen was repaired, but Docling
reported that pages 6–10 exceeded its page-separator analysis limit. Reading
order fell back to a weaker mode. The repair system correctly preserved this
unrelated warning instead of declaring the document clean.

The official `docs/` directory has not been replaced. Accepted documents are
staged under:

```text
work/corpus-runs/corpus-v4-evidence-repaired/docs/
```

## What comes next?

We must resolve the remaining HNSW reading-order uncertainty. Options include:

1. visually compare the affected pages with the extracted order;
2. compare those pages against another layout-aware extractor;
3. accept a different extractor only if its output passes the same quality gate;
4. keep the document quarantined and use an eight-document corpus.

Only after every chosen corpus document is accepted should we promote the staged
files into `docs/`. The next retrieval-preparation topic will then be chunking:
how to divide accepted documents into searchable units without losing source,
heading, page, and offset provenance.

## Suggested code-reading order

Read the implementation in this order:

1. `/Users/admin/sophons/src/sophons/parsers/blob.py`
2. `/Users/admin/sophons/src/sophons/parsers/base.py`
3. `/Users/admin/sophons/src/sophons/parsers/elements.py`
4. `/Users/admin/sophons/src/sophons/parsers/docling.py`
5. `/Users/admin/sophons/src/sophons/parsers/cleaners.py`
6. `/Users/admin/sophons/src/sophons/parsers/quality.py`
7. `/Users/admin/sophons/src/sophons/parsers/repairs.py`
8. `/Users/admin/sophons/src/sophons/parsers/extraction.py`
9. `/Users/admin/sophons/src/sophons/parsers/artifacts.py`
10. `/Users/admin/retrieval-from-scratch/scripts/prepare_corpus_sophons.py`
