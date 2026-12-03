import json

import pytest

from backend.search import bm25, tfidf
from pipeline.build_index import tokenize


@pytest.fixture
def chunks_file(tmp_path):
    chunks = [
        {
            "chunk_id": "course-search",
            "title": "Course Search",
            "course": "CS410",
            "doc_type": "lecture",
            "source_file": "course-search.pdf",
            "text": "Course-search information retrieval.",
            "tokens": tokenize("Course-search information retrieval."),
        },
        {
            "chunk_id": "machine-learning",
            "title": "Machine Learning",
            "course": "CS410",
            "doc_type": "lecture",
            "source_file": "machine-learning.pdf",
            "text": "Machine learning models.",
            "tokens": tokenize("Machine learning models."),
        },
    ]
    path = tmp_path / "chunks.json"
    path.write_text(json.dumps(chunks), encoding="utf-8")
    return path


def _use_test_chunks(monkeypatch, chunks_file):
    monkeypatch.setattr(bm25, "DATA_PATH", chunks_file)
    monkeypatch.setattr(bm25, "_chunks", None)
    monkeypatch.setattr(bm25, "_bm25", None)
    monkeypatch.setattr(bm25, "_bm25_k1", None)
    monkeypatch.setattr(bm25, "_bm25_b", None)

    monkeypatch.setattr(tfidf, "DATA_PATH", chunks_file)
    monkeypatch.setattr(tfidf, "_chunks", None)
    monkeypatch.setattr(tfidf, "_vectorizer", None)
    monkeypatch.setattr(tfidf, "_document_matrix", None)


@pytest.mark.parametrize(
    ("search", "query"),
    [
        (bm25.search_bm25, "quantum"),
        (tfidf.search_tfidf, "quantum"),
    ],
)
def test_search_returns_no_results_when_query_has_no_match(
    monkeypatch,
    chunks_file,
    search,
    query,
):
    _use_test_chunks(monkeypatch, chunks_file)

    assert search(query) == []


def test_bm25_uses_index_tokenizer_for_punctuated_query(
    monkeypatch,
    chunks_file,
):
    _use_test_chunks(monkeypatch, chunks_file)

    results = bm25.search_bm25("course-search,")

    assert [result["chunk_id"] for result in results] == ["course-search"]
