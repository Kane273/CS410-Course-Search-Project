import json
import os
import re
import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from .chunk import chunk_text
from .clean import clean_text
from .extract import load_documents

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "chunks.json"

CHUNK_SIZE = 400
CHUNK_OVERLAP = 50

TOKEN_PATTERN = re.compile(r"[^\W\d_](?:\+\+|#)|[^\W_]+(?:[.-][^\W_]+)*")


def tokenize(text: str) -> list[str]:
    tokens = []

    for token in TOKEN_PATTERN.findall(text.casefold()):
        tokens.append(token)

        if "-" in token:
            tokens.extend(token.split("-"))
                  
    return tokens   

def iter_document_pages(
    document: dict[str, Any],
) -> Iterator[tuple[int | None, str]]:
    raw_text = document.get("text", "")

    if not isinstance(raw_text, str):
        raise TypeError("Document text needs to be a string.")

    has_page_limits = "\f" in raw_text
    starting_page = document.get("page")

    if(
        not isinstance(starting_page, int)
        or isinstance(starting_page, bool)
     ):
        starting_page = (1 if has_page_limits else None)

    for page_offset, raw_page_text in enumerate(raw_text.split("\f")):
        if starting_page is None:
            page_number = None 
        else:
            page_number = starting_page + page_offset 

        yield page_number, raw_page_text



def build_chunks(documents: list[dict],) -> list[dict]:
    chunks: list[dict] = []

    for document in documents:
        chunk_index = 0

        for page_number, raw_page_text in iter_document_pages(document):
            
            cleaned_page_text = clean_text(raw_page_text)

            if not cleaned_page_text:
                continue

            page_chunks = chunk_text(
                cleaned_page_text,
                CHUNK_SIZE,
                CHUNK_OVERLAP,
            )

            for chunk_content in page_chunks:
                chunk = {
                    "chunk_id": f"{document['doc_id']}_{chunk_index:04d}",
                    "doc_id": document["doc_id"],
                    "course": document.get("course"),
                    "doc_type": document.get("doc_type"),
                    "title": document.get("title"),
                    "source_file": document.get("source_file"),
                    "section": document.get("section"),
                    "page": page_number,
                    "text": chunk_content,
                    "tokens": tokenize(chunk_content),
                }

                chunks.append(chunk)
                chunk_index += 1

    return chunks


def write_chunks(chunks: list[dict], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    temporary_path: Path | None = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=output_path.parent,
            prefix=f".{output_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)

            json.dump(
                chunks,
                temporary_file,
                indent=2,
                ensure_ascii=False,
            )

            temporary_file.flush()
            os.fsync(temporary_file.fileno())

        temporary_path.replace(output_path)
    except Exception:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise

def main() -> None:
    documents = load_documents()
    chunks = build_chunks(documents)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    write_chunks(chunks, OUTPUT_PATH)

    print(f"Loaded {len(documents)} documents")
    print(f"Wrote {len(chunks)} chunks to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
