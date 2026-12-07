import pytest

from app.chunking import build_document_chunks, chunk_words


def test_empty_text_returns_no_chunks():
    assert chunk_words("") == []


def test_short_text_returns_one_chunk():
    result = chunk_words("one two three", size=4, overlap=1)

    assert result == ["one two three"]


def test_overlap_repeats_boundary_words():
    result = chunk_words(
        "one two three four five six seven",
        size=4,
        overlap=1,
    )

    assert result == [
        "one two three four",
        "four five six seven",
    ]


def test_invalid_overlap_is_rejected():
    with pytest.raises(ValueError):
        chunk_words("one two three", size=2, overlap=2)


def test_pdf_page_metadata_is_preserved():
    pages = [
        {"page_number": 1, "text": "First page text"},
        {"page_number": 2, "text": "Second page text"},
    ]

    chunks = build_document_chunks(
        document_id="test-doc",
        document_name="handbook.pdf",
        pages=pages,
        size=10,
        overlap=1,
    )

    assert len(chunks) == 2
    assert chunks[0]["page_number"] == 1
    assert chunks[1]["page_number"] == 2
    assert chunks[0]["chunk_number"] == 1
    assert chunks[1]["chunk_number"] == 2
    assert chunks[0]["document_id"] == "test-doc"


def test_text_file_has_no_page_number():
    pages = [
        {"page_number": None, "text": "A short text document"}
    ]

    chunks = build_document_chunks(
        document_id="test-doc",
        document_name="handbook.txt",
        pages=pages,
        size=10,
        overlap=1,
    )

    assert chunks[0]["page_number"] is None