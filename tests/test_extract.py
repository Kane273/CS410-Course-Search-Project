import json

import pytest

from pipeline.extract import load_documents, validate_document


def write_json(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")

def test_loads_valid_documents(tmp_path):
     input_path = tmp_path / "documents.json"
     documents = [
         {"doc_id": "1", "text": "First document."},
         {"doc_id": "2", "text": "Second document."},
     ]
     write_json(input_path, documents)
     
     assert load_documents(input_path) == documents

def test_missing_file_raises_clear_error(tmp_path):
    input_path = tmp_path / "missing.json"

    with pytest.raises(FileNotFoundError, match="Could not find"):
        load_documents(input_path)

def test_rejects_invalid_json(tmp_path):
    input_path = tmp_path / "documents.json"
    input_path.write_text("{invalid", encoding="utf-8")

    with pytest.raises(ValueError, match="valid JSON"):
        load_documents(input_path)

def test_reject_non_list_json(tmp_path):
     input_path = tmp_path / "documents.json"
     write_json(input_path, {"doc_id": "1", "text": "Document"})

     with pytest.raises(TypeError, match="Expected a list"):
         load_documents(input_path)

def test_rejects_duplicate_document_ids(tmp_path):
     input_path = tmp_path / "documents.json"
     documents = [
          {"doc_id": "same", "text": "First document."},
          {"doc_id": "same", "text": "Second document."},
     ]
     write_json(input_path, documents)

     with pytest.raises(ValueError, match="duplicate doc_id"):
          load_documents(input_path)

@pytest.mark.parametrize("document_id", ["", "  ", "\t\n", True, False, None, 0, 1, 1.5,])
def tests_rejects_invalid_document_ids(document_id):
     document = {"doc_id": document_id, "text": "Valid document text.",}

     with pytest.raises(ValueError, match="string 'doc_id'"):
      validate_document(document, 0)

@pytest.mark.parametrize("document_id", ["lecture-01", "0", "42", "cs410-notes"],)
def test_accepts_valid_document_ids(document_id):
     document = {"doc_id": document_id, "text": "Valid document text.",}
     validate_document(document, 0)

def test_rejects_integer_document_id(tmp_path):
    input_path = tmp_path / "documents.json"
    write_json(input_path,
               [{"doc_id": "1", "text": "String ID"}, 
                {"doc_id": 1, "text": "Integer ID"},
            ],
        )
    with pytest.raises(ValueError, match="string 'doc_id'"):
            load_documents(input_path)
