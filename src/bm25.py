"""Interfaces for the BM25 learning exercise."""


def bm25_scores(
    query_terms: list[str],
    documents: list[list[str]],
    k1: float = 1.5,
    b: float = 0.75,
) -> list[float]:
    """Calculate one BM25 relevance score per tokenized document.

    Args:
        query_terms: The tokenized query terms.
        documents: A corpus where each document is an ordered list of tokens.
        k1: Term-frequency saturation parameter.
        b: Document-length normalization parameter.

    Returns:
        Scores aligned by index with ``documents``.
    """
    raise NotImplementedError


def rank_bm25(
    query_terms: list[str],
    documents: list[list[str]],
    limit: int | None = None,
) -> list[tuple[int, float]]:
    """Rank tokenized documents for a tokenized query using BM25.

    Args:
        query_terms: The tokenized query terms.
        documents: A corpus where each document is an ordered list of tokens.
        limit: Optional maximum number of ranked results to return.

    Returns:
        ``(document_index, score)`` pairs ordered from highest to lowest score.
    """
    raise NotImplementedError
