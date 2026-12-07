# app/chunking.py

def chunk_words(
    text: str,
    size: int = 400,
    overlap: int = 40,
) -> list[str]:
    """
    Split text into word-based chunks with an optional overlap.
    """
    if size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= size:
        raise ValueError(
            "Overlap must be zero or greater and smaller than chunk size."
        )

    words = text.split()

    chunks = []
    start = 0

    while start < len(words):
        end = start + size

        chunk = " ".join(words[start:end])
        chunks.append(chunk)

        if end >= len(words):
            break

        start += size - overlap

    return chunks

def build_document_chunks(
    document_id: str,
    document_name: str,
    pages: list[dict],
    size: int = 400,
    overlap: int = 40,
) -> list[dict]:
    """
    Create source-aware chunks from extracted document pages.

    Each item in pages should contain:
    - page_number: an integer for PDFs, or None for text files
    - text: the extracted text
    """
    document_chunks = []
    chunk_number = 1

    for page in pages:
        page_chunks = chunk_words(
            page["text"],
            size=size,
            overlap=overlap,
        )

        for content in page_chunks:
            document_chunks.append(
                {
                    "document_id": document_id,
                    "document_name": document_name,
                    "chunk_number": chunk_number,
                    "page_number": page["page_number"],
                    "content": content,
                }
            )

            chunk_number += 1

    return document_chunks