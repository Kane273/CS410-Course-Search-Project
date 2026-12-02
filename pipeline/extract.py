import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCUMENTS_PATH = PROJECT_ROOT / "data" / "documents.json"


def validate_document(document: Any, index: int) -> None:
    if not isinstance(document, dict):
        raise TypeError(f"Document {index} must be a JSON object.")
    
    document_id = document.get("doc_id")
    text = document.get("text")

    if not isinstance(document_id, str) or not document_id.strip():
        raise ValueError(f"Document {index} must have a non-empty string 'doc_id'.")

    if not isinstance(text, str) or not text.strip():
        raise ValueError(f"Document {index} must contain non-empty text.")


def load_documents(path: Path = DOCUMENTS_PATH) -> list[dict[str, Any]]:
    try:
        with path.open("r", encoding="utf-8") as input_file:
            documents = json.load(input_file)
    except FileNotFoundError as file_error:
        raise FileNotFoundError(f"Could not find the document file: {path}") from file_error
    except (json.JSONDecodeError, UnicodeDecodeError) as decode_error:
        raise ValueError(f"Could not read valid JSON from {path}: {decode_error}") from decode_error
    
    if not isinstance(documents, list):
        raise TypeError(f"Expected a list of documents in {path}.")

    seen_document_ids: set[str] = set()

    for index, document in enumerate(documents):
        validate_document(document, index)

        document_id = document["doc_id"]

        if document_id in seen_document_ids:
            raise ValueError(f"Document {index} has duplicate doc_id {document_id!r}.")
        
        seen_document_ids.add(document_id)

    return documents


def main() -> None:
    documents = load_documents()
    print(f"Loaded {len(documents)} documents from {DOCUMENTS_PATH}")


if __name__ == "__main__":
    main()

