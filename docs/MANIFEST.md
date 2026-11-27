# Corpus manifest

Prepared with `scripts/prepare_docs.py` using pypdf 6.21.4. Word counts use whitespace-delimited tokens (`wc -w`). The source PDFs in `raw/` were not modified.

| Source | Title | Cleaned file | Word count | Extraction problems |
|---|---|---|---:|---|
| `raw/1603.09320v4.pdf` | Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs | `1603.09320v4.txt` | 11,234 | Body text is searchable. Mathematical notation, algorithms, tables, and figure captions lose visual structure. pypdf reported rotated text, so some rotated plot labels are absent or incomplete. |
| `raw/2004.04906v3.pdf` | Dense Passage Retrieval for Open-Domain Question Answering | `2004.04906v3.txt` | 8,557 | Two-column reading order is substantially correct. Ligatures are preserved as Unicode; equations, tables, footnotes, and figure captions are flattened. A few author-name glyphs and words have PDF font artifacts. |
| `raw/2004.12832v2.pdf` | ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT | `2004.12832v2.txt` | 9,233 | Significant embedded-font encoding defects: strings such as `Kha/t_tab`, `/f_ine`, and `/T_he` occur throughout. Tables, equations, and figures are flattened. Exact-term evaluation should avoid affected words or use a better source PDF. |
| `raw/2104.08663v4.pdf` | BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models | `2104.08663v4.txt` | 14,039 | Prose reading order is generally reliable. Numerous benchmark tables are flattened and may mix headers with values; mathematical notation and figure text are not structurally preserved. |
| `raw/2109.10086v1.pdf` | SPLADE v2: Sparse Lexical and Expansion Model for Information Retrieval | `2109.10086v1.txt` | 4,573 | Prose is generally reliable. Two-column tables, formulas, bibliography entries, and figure captions are flattened; table values should not be treated as row-accurate. |
| `raw/2112.09118v4.pdf` | Unsupervised Dense Information Retrieval with Contrastive Learning | `2112.09118v4.txt` | 11,695 | Prose is generally reliable. Equations, appendix tables, figure labels, and symbol-heavy passages are flattened and may have ambiguous reading order. |
| `raw/2212.10496v1.pdf` | Precise Zero-Shot Dense Retrieval without Relevance Labels | `2212.10496v1.txt` | 6,035 | Two-column prose is substantially correct. Tables, formulas, footnotes, and figure captions are flattened; some adjacent text lacks spacing because of the source PDF encoding. |
| `raw/robertson_foundations.pdf` | The Probabilistic Relevance Framework: BM25 and Beyond | `robertson_foundations.txt` | 16,435 | Prose and numbered headings are present. Dense mathematical notation, subscripts, tables, and diagrams lose layout. pypdf reported incomplete CFF Type1 font parsing, so some formula symbols may be missing or incorrectly encoded. |

## Corpus-level cautions

- No document appears to be image-only or fully scanned; all eight contain extractable text.
- Repeated page-edge text and standalone page numbers are removed heuristically.
- Soft and line-end hyphenation is rejoined. Unicode ligatures such as `ﬁ` and `ﬀ` remain unchanged to avoid silently altering source wording.
- PDF extraction cannot preserve table cell relationships, mathematical layout, or figure geometry in plain text. Exact-term evaluation queries should target prose that has been visually checked against the PDF.
