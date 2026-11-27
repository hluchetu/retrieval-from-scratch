# Chunking from first principles

## 1. What problem does chunking solve?

Extraction gives us an ordered document. Retrieval needs smaller searchable
units. A whole paper is usually too broad: it can match a query even when the
relevant passage occupies only one paragraph. A fragment that is too small has
the opposite problem: it may contain a matching term but not enough context to
explain what the term means.

Chunking transforms one ordered document into an ordered sequence of retrieval
units:

```text
document D = [element 0, element 1, ..., element n]
                         ↓
chunks C = [chunk 0, chunk 1, ..., chunk m]
```

A chunk is not merely a substring. It should contain:

- text that can be searched;
- a stable identity;
- the source document identity;
- its position in that source;
- structural context such as the enclosing section;
- quality and provenance information inherited from extraction.

## 2. The central trade-off

Chunking balances two competing goals.

**Specificity:** a chunk should discuss a focused idea, so a match is meaningful.

**Context:** a chunk should contain enough surrounding material to interpret the
idea correctly.

Larger chunks preserve more context but introduce unrelated terms. Smaller
chunks are more focused but can separate a definition from its subject, a claim
from its evidence, or a pronoun from the noun it refers to.

There is no universally correct chunk size. The correct policy depends on the
documents, queries, retrieval algorithm and evaluation target.

## 3. Four separate decisions

Every chunker makes four decisions, even when a library hides them.

### 3.1 What is the atomic unit?

An atomic unit is the smallest piece the policy promises not to divide.
Possible units include:

- characters;
- tokens;
- sentences;
- paragraphs;
- extracted elements such as headings, tables and captions.

Character chunking can cut words or sentences. Sentence chunking preserves
sentences but can separate related sentences. Element-aware chunking can keep a
table intact, although that may create an oversized chunk.

### 3.2 Where are boundaries allowed?

A boundary is a permitted place to end one chunk and begin another. From weakest
to strongest, common signals are:

```text
character < word < sentence < paragraph < section < document
```

Good boundaries often coincide with a change of topic or structure. A section
heading is stronger evidence of a topic change than a space.

### 3.3 How is size measured?

Common size units are characters, words and model tokens.

- Characters are deterministic and require no tokenizer.
- Words are intuitive but language-dependent.
- Tokens reflect model limits but depend on a particular tokenizer.

The unit must be explicit. A parameter named `chunk_size=500` is ambiguous
unless the interface says whether it means characters, words or tokens.

### 3.4 Is content repeated between adjacent chunks?

Overlap copies material from the end of one chunk into the next. It can protect
context near a boundary, but it has costs:

- a larger index;
- duplicate search results;
- repeated term counts;
- harder provenance because copied text has more than one chunk location.

Overlap is a policy choice, not an automatic improvement.

## 4. A minimal example

Suppose extraction produced:

```text
2 Background

BM25 is a sparse retrieval function. It scores a document using term frequency.

Dense retrieval represents queries and passages as vectors.
```

A fixed-width character splitter might divide `term frequency` across chunks.
A paragraph-aware splitter can preserve both paragraphs. A structure-aware
splitter can also record that both paragraphs belong under `2 Background`.

The resulting retrieval records might be conceptualized as:

```text
chunk 0
  text: "BM25 is ... term frequency."
  source: paper.txt
  heading_path: ["2 Background"]
  start/end: source offsets

chunk 1
  text: "Dense retrieval ... vectors."
  source: paper.txt
  heading_path: ["2 Background"]
  start/end: source offsets
```

The heading path need not be duplicated into the searchable text. Keeping text
and metadata separate lets us test that decision later.

## 5. Properties worth preserving

Before choosing an algorithm, define its invariants.

### Order

If chunk A precedes chunk B in the source, their chunk indexes should reflect
that order.

### Coverage

Every intended source element should occur in at least one chunk. A chunker must
not silently lose text.

### Traceability

Given a search result, we should be able to locate the corresponding source
document, elements, pages or character offsets.

### Boundary integrity

Protected units such as tables or paragraphs should not be split accidentally.

### Determinism

The same document and policy should produce the same chunks and identifiers.

### Isolation

A chunk must never combine content from two source documents.

### Quality propagation

Extraction warnings relevant to included elements should remain visible on the
chunk. Chunking must not make unreliable extraction look trustworthy.

## 6. Baseline policies to study

### Fixed-width chunking

Move through the text by a constant window size. With overlap, the next start is:

```text
step = chunk_size - overlap
```

This is an important experimental baseline because it is simple and
deterministic. Its weakness is that boundaries ignore language and structure.

### Recursive separator chunking

Try strong separators first, such as blank lines. If a resulting piece is still
too large, retry it with weaker separators:

```text
blank line → newline → sentence boundary → space → character
```

This preserves natural boundaries when possible while still enforcing a size
limit. The apparent simplicity hides important questions: whether separators
are retained, how small pieces are merged, and how overlap is selected.

### Structure-aware chunking

Begin with extracted elements rather than flattened text. Pack consecutive
elements while respecting structural boundaries:

```text
heading
paragraph
paragraph
table
caption
```

A structure-aware policy may keep a table whole even when it exceeds the target
size. This treats size as a soft target and structure as the stronger invariant.

## 7. How Sophons approaches the problem

Sophons has two implementations worth comparing.

### RecursiveCharacterSplitter

File:
`/Users/admin/sophons/src/sophons/splitters/recursive.py`

Its stages are:

1. Validate chunk size and overlap.
2. Strip the input and return no chunks for empty text.
3. Recursively split using progressively weaker separators.
4. Merge the small pieces back up to the size target.
5. Add character overlap while merging.
6. Wrap each resulting string in a `Document` with `parent_id` and
   `chunk_index` metadata.

Important observation: this version measures size and overlap in Python
characters. Its overlap is the last *N characters*, so it can begin inside a
word. The test containing `"amma delta"` demonstrates that behavior. That is a
design decision to evaluate, not something to copy unconsciously.

### StructureAwareSplitter

Files:

- `/Users/admin/sophons/src/sophons/parsers/structure.py`
- `/Users/admin/sophons/src/sophons/splitters/structure.py`
- `/Users/admin/sophons/src/sophons/parsers/elements.py`

`TextStructureParser` first converts visible text into `DocumentBlock` objects.
Each block records content, kind, heading path and source line range. The
splitter then packs consecutive blocks until it encounters:

- a new heading;
- a different heading path; or
- a target-size overflow.

For extraction output, `split_parsed()` operates directly on `Element` objects.
It preserves element IDs, character offsets, page numbers, extraction methods
and quality flags. It also rejoins elements marked as a sentence continued
across a page boundary.

This separation is architecturally important:

```text
recognize structure → choose chunk boundaries → emit retrieval records
```

Parsing answers “what kind of unit is this?” Chunking answers “which adjacent
units belong in one retrieval record?”

## 8. Questions to ask while reading Sophons

Read `RecursiveCharacterSplitter` first and answer:

1. Why does `_split_recursive` create small pieces before `_merge_pieces`
   creates final chunks?
2. Why does `_split_keep_separator` retain separators?
3. Can `_overlap_text` start inside a word or sentence?
4. Is every emitted chunk guaranteed to be at most `chunk_size`?
5. What information is lost when input is only a flat string?

Then read `StructureAwareSplitter` and answer:

1. Why is `max_chunk_size` a soft rather than hard limit?
2. Why does a heading force the pending chunk to be emitted?
3. Why are `element_ids`, offsets and pages stored in metadata?
4. Why does this splitter use no overlap?
5. What happens when one paragraph or table is larger than the target?

## 9. Our implementation sequence

To learn rather than copy, implement and evaluate policies in increasing order
of sophistication:

1. Fixed-width characters, no overlap.
2. Fixed-width characters with overlap.
3. Paragraph-preserving packing.
4. Recursive natural-boundary splitting.
5. Element-aware chunking from `ParsedDocument`.

Keep each policy available as an experimental baseline. Do not replace the
simple implementations when a better one is added: comparisons are the point of
the chunking study.

Before indexing anything, test coverage, order, traceability, deterministic
output and boundary behavior. Retrieval quality will later be measured with the
same query set across chunking policies.
