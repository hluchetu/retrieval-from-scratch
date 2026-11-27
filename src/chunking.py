"""Interfaces for document chunking exercises."""


def chunk_text(text: str, chunk_size: int, overlap: int = 0) -> list[str]:
    """Split text into ordered chunks.

    Args:
        text: The complete document text to split.
        chunk_size: The target maximum chunk size, measured by the eventual
            implementation's documented unit.
        overlap: The amount of content shared by adjacent chunks, measured in
            the same unit as ``chunk_size``.

    Returns:
        A list of chunks in their original document order.
    """
    raise NotImplementedError
