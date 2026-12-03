import json
from pathlib import Path
from typing import Any
import re
#pdf extraction lib
import pymupdf
##CS 410 
##fall 2026
#start from the repo folder so the script can find the input and output folders
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCUMENTS_PATH = PROJECT_ROOT / "data" / "processed" / "documents.json"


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
    transcripts_dir = PROJECT_ROOT / "data" / "raw" / "transcripts"
    documents = []

    for path in sorted(transcripts_dir.glob("*.txt")):
        #keep the line breaks for the cleaning step
        text = path.read_text(encoding="utf-8-sig")
        if not text.strip():
            print(f"Skipping empty transcript {path.name}")
            continue

        #week 2 postings use document ids to tell us which documents contain a term
        #use the file name for a repeatable id and keep the source for the search results
        document = {
            "doc_id": f"transcript_{path.stem}",
            "course": "CS410",
            "doc_type": "transcript",
            "title": path.stem.replace("_", " ").title(),
            "source_file": path.name,
            "text": text,
        }
        documents.append(document)
    slides_dir = PROJECT_ROOT / "data" / "raw" / "slides"
    books_dir = PROJECT_ROOT / "data" / "raw" / "books"

    #read lecture slides and textbook with the same pdf extractor
    pdf_paths = sorted(slides_dir.glob("*.pdf"))
    pdf_paths += sorted(books_dir.glob("*.pdf"))

    for path in pdf_paths:
        pages = []
        chapters = []

        with pymupdf.open(path) as pdf:
            #use numbered bookmarks for book chapters
            if path.parent == books_dir:
                for level, title, page_number in pdf.get_toc():
                    if level == 1 and re.match(r"^\d+\.\s", title):
                        chapters.append((page_number, title))

            #keep empty pages in place so page numbers stay correct
            for page in pdf:
                pages.append(page.get_text(sort=True))

        #mark the page breaks so the chunker can keep track of page numbers \f is delimter 
        text = "\f".join(pages)
        if not text.strip():
            print(f"Skipping {path.name} because it has no extractable text")
            continue

        #keep the pages before chapter 1 and handle pdfs without chapter bookmarks
        sections = [(1, None)]
        if chapters and chapters[0][0] == 1:
            sections = []
        sections.extend(chapters)

        #the next chapter tells us where the current one ends
        end_pages = [start for start, _ in sections[1:]] + [len(pages) + 1]

        for (start, section), end in zip(sections, end_pages):
            section_text = "\f".join(pages[start - 1:end - 1])
            if not section_text.strip():
                continue

            doc_id = f"pdf_{path.stem}"
            if chapters:
                doc_id = f"{doc_id}_p{start}"

            document = {
                "doc_id": doc_id,
                "course": "CS410",
                "doc_type": "pdf",
                "title": path.stem.replace("_", " ").title(),
                "source_file": path.name,
                "section": section,
                "page": start,
                "text": section_text,
            }
            documents.append(document)
    if not documents:
        raise SystemExit("No txt or pdf files with text found in data/raw")

    #save the docs where the chunk builder expects them
    DOCUMENTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with DOCUMENTS_PATH.open("w", encoding="utf-8") as output_file:
        json.dump(documents, output_file, ensure_ascii=False, indent=2)

    print(f"Saved {len(documents)} documents to {DOCUMENTS_PATH}")


if __name__ == "__main__":
    main()

