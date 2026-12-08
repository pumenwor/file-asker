from app.retrieval import get_terms, keyword_search


def test_terms_are_lowercase_and_unique():
    assert get_terms("Assessment, assessment!") == {"assessment"}


def test_matching_chunk_is_returned():
    chunks = [
        {
            "id": "chunk-1",
            "content": "A student should notify their tutor.",
        },
        {
            "id": "chunk-2",
            "content": "Library books are due on Friday.",
        },
    ]

    results = keyword_search("student tutor", chunks)

    assert len(results) == 1
    assert results[0]["id"] == "chunk-1"
    assert results[0]["score"] == 2


def test_no_matching_terms_returns_empty_list():
    chunks = [
        {
            "id": "chunk-1",
            "content": "Students attend classes.",
        }
    ]

    assert keyword_search("pineapples", chunks) == []


def test_higher_score_comes_first():
    chunks = [
        {
            "id": "chunk-1",
            "content": "The tutor is available.",
        },
        {
            "id": "chunk-2",
            "content": "The tutor reviews assessments.",
        },
    ]

    results = keyword_search("tutor assessments", chunks)

    assert results[0]["id"] == "chunk-2"
    assert results[0]["score"] == 2
    assert results[1]["id"] == "chunk-1"
    assert results[1]["score"] == 1


def test_limit_restricts_number_of_results():
    chunks = [
        {"id": "chunk-1", "content": "student"},
        {"id": "chunk-2", "content": "student"},
        {"id": "chunk-3", "content": "student"},
    ]

    results = keyword_search("student", chunks, limit=2)

    assert len(results) == 2