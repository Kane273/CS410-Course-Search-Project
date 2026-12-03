import json
from pathlib import Path

import pytest

from pipeline import build_index
from pipeline.build_index import build_chunks, tokenize, write_chunks


def test_tokenize_normalizes_case():
    assert tokenize("Search COURSE 410") == ["search", "course", "410"]

def test_tokenize_preserves_unicode_words(): 
    assert tokenize("Résumé naïve") == ["résumé", "naïve"]


def test_tokenize_preserves_accented_words():
    assert tokenize("Résumé naïve café") == ["résumé", "naïve", "café",]


def test_tokenize_preserves_programming_languages():
    assert tokenize("C++ C# Python3") == ["c++", "c#", "python3",]

def test_tokenize_handles_hyphenated_unicode_words():
    assert tokenize("café-style") == ["café-style", "café", "style",]

def test_tokenize_expands_hyphenated_terms():
    assert tokenize("course-search") == ["course-search", "course", "search",]

def test_build_chunks_preserves_document_metadata():
    documents = [
        {
            "doc_id": "lecture-01",
            "text": "Introduction to information retrieval.",
            "course": "CS410",
            "title": "Introduction",
            "page": 1,
        }
    ]

    chunks = build_chunks(documents)

    assert len(chunks) == 1
    assert chunks[0]["chunk_id"] == "lecture-01_0000"
    assert chunks[0]["doc_id"] == "lecture-01"
    assert chunks[0]["course"] == "CS410"
    assert chunks[0]["title"] == "Introduction"
    assert chunks[0]["page"] == 1
    assert chunks[0]["text"] == ("Introduction to information retrieval.")
    assert chunks[0]["tokens"] == ["introduction", "to", "information", "retrieval",]

def test_build_chunks_skips_blank_documents():
    documents = [{"doc_id": "empty", "text": "  "}]

    assert build_chunks(documents) == []


def test_write_chunks_writes_valid_json(tmp_path):
    output_path = tmp_path / "processed" / "chunks.json"
    chunks = [
        {
            "chunk_id": "doc-1_0000",
            "doc_id": "doc-1",
            "text": "Test content",
            "tokens": ["test", "content"],
        }
    ]

    write_chunks(chunks, output_path)

    assert json.loads(output_path.read_text(encoding="utf-8")) == chunks

def test_write_chunks_replaces_existing_output(tmp_path):
    output_path = tmp_path / "chunks.json"
    output_path.write_text('{"old":true}', encoding="utf-8")
    write_chunks([{"chunk_id": "new"}], output_path)

    assert json.loads(output_path.read_text(encoding="utf-8")) == [{"chunk_id": "new"}]


def test_write_failure_preserves_existing_output(tmp_path, monkeypatch,):
    output_path = tmp_path / "chunks.json"
    original_content = '[{"chunk_id": "existing"}]'
    output_path.write_text(original_content, encoding="utf-8")

    def failing_dump(*args, **kwargs):
        raise OSError("simulated write failure")
    monkeypatch.setattr(build_index.json, "dump", failing_dump)

    with pytest.raises(OSError, match="simulated write failure"):
        write_chunks([{"chunk_id": "new"}], output_path)

    assert output_path.read_text(encoding="utf-8") == original_content
    assert list(tmp_path.glob("*.tmp")) == []


def test_replace_failure_preserves_existing_output(
    tmp_path,
    monkeypatch,
):
    output_path = tmp_path / "chunks.json"
    original_content = '[{"chunk_id": "existing"}]'

    output_path.write_text(
        original_content,
        encoding="utf-8",
    )

    def failing_replace(self, target):
        raise OSError("simulated replacement failure")

    monkeypatch.setattr(Path, "replace", failing_replace)

    with pytest.raises(
        OSError,
        match="simulated replacement failure",
    ):
        write_chunks(
            [{"chunk_id": "new"}],
            output_path,
        )

    assert (
        output_path.read_text(encoding="utf-8")
        == original_content
    )

    temporary_files = [
        path
        for path in tmp_path.iterdir()
        if path.suffix == ".tmp"
    ]
    assert temporary_files == []


def test_build_chunk_keep_pdf_page_numbers():
    documents = [
        {
            "doc_id": "book-01",
            "text": (
                "Content from page one."
                "\f"
                "Content from page two."
                "\f"
                "Content from page three."
            ),
        }
    ]

    chunks = build_chunks(documents)

    
    assert [chunk["page"] for chunk in chunks] == [
        1,
        2,
        3,
    ]
    assert [chunk["text"] for chunk in chunks] == [
        "Content from page one.",
        "Content from page two.",
        "Content from page three.",
    ]

def test_empty_pdf_pages_keep_page_positions():
    documents = [
        {
            "doc_id": "book-01",
            "text": "Page one\f       \fPage three",
        }
    ]

    chunks = build_chunks(documents)

    assert [chunk["page"] for chunk in chunks] == [1, 3]
    assert [chunk["text"] for chunk in chunks] == [
        "Page one",
        "Page three",
    ]


def test_chunks_do_not_overstep_pdf_page_limits(monkeypatch,):
        monkeypatch.setattr(
            build_index,
            "CHUNK_SIZE",
            3,
        )
        monkeypatch.setattr(
            build_index,
            "CHUNK_OVERLAP",
            0,
        )

        documents = [
            {
                "doc_id": "book-01",
                "text": "one two three four\fpage two words",
            }
        ]

        chunks = build_index.build_chunks(documents)

        assert [chunk["page"] for chunk in chunks] == [
            1,
            1,
            2,
        ]
        assert [chunk["text"] for chunk in chunks] == [
            "one two three",
            "four",
            "page two words",
        ]
