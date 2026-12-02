import json

from pipeline.build_index import build_chunks, write_chunks
from pipeline.extract import load_documents


def test_pipeline_create_page_chunks(tmp_path):
    input_path = tmp_path / "documents.json"
    output_path = tmp_path / "processed" / "chunks.json"

    source_documents = [
        {
            "doc_id": "book-01",
            "course": "CS410",
            "doc_type": "book",
            "title": "Information Retrieval",
            "source_file": "book.pdf",
            "page": 1,
            "text": (
                " Introduction to retrieval.  "
                "\f"
                "Indexing\nand tokenization."
                "\f"
                " Search and ranking. "
            ),
        }
    ]

    input_path.write_text(json.dumps(source_documents), encoding="utf-8",)

    documents = load_documents(input_path)
    chunks = build_chunks(documents)
    write_chunks(chunks, output_path)


    written_chunks = json.loads(output_path.read_text(encoding="utf-8"))

    assert written_chunks == chunks
    assert len(written_chunks) == 3

    assert [chunk["page"] for chunk in written_chunks] == [
        1,
        2,
        3,
    ]

    assert [chunk["text"] for chunk in written_chunks] == [
        "Introduction to retrieval.",
        "Indexing and tokenization.",
        "Search and ranking.",
    ]

    assert [chunk["chunk_id"] for chunk in written_chunks ] == [
        "book-01_0000",
        "book-01_0001",
        "book-01_0002",
    ]

    assert written_chunks[0]["course"] == "CS410"
    assert written_chunks[0]["title"] == ("Information Retrieval")

    assert written_chunks[0]["tokens"] == [
        "introduction",
        "to",
        "retrieval",
    ]

    assert output_path.exists()


def test_pipeline_keeps_empty_page_positions(tmp_path):
    input_path = tmp_path / "documents.json"
    output_path = tmp_path / "processed" / "chunks.json"

    input_path.write_text(
        json.dumps(
            [
                {
                    "doc_id": "book-01",
                    "text": "Page one\f    \fPage three",
                }
            ]
        ),
        encoding ="utf-8",
    )

    documents = load_documents(input_path)
    chunks = build_chunks(documents)
    write_chunks(chunks, output_path)

    written_chunks = json.loads(
        output_path.read_text(encoding="utf-8")
    )

    assert [chunk["page"] for chunk in written_chunks] == [
        1,
        3,
    ]