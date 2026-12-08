# app/retrieval.py

import re


def get_terms(text: str) -> set[str]:
    """
    Convert text to a set of lowercase word-like terms.
    """
    return set(re.findall(r"\w+", text.lower()))


def keyword_search(
    question: str,
    chunks: list[dict],
    limit: int = 3,
) -> list[dict]:
    """
    Rank chunks by the number of distinct words shared with the question.

    Only chunks with at least one shared word are returned.
    """
    question_terms = get_terms(question)
    scored_chunks = []

    for chunk in chunks:
        chunk_terms = get_terms(chunk["content"])
        score = len(question_terms & chunk_terms)

        if score > 0:
            result = {
                **chunk,
                "score": score,
            }
            scored_chunks.append(result)

    scored_chunks.sort(
        key=lambda result: result["score"],
        reverse=True,
    )

    return scored_chunks[:limit]