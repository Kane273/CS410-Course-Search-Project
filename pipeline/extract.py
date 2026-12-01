import json
from pathlib import Path
#pdf extraction lib
import pymupdf
##CS 410 
##fall 2026
#start from the repo folder so the script can find the input and output folders
project_root = Path(__file__).resolve().parents[1]
transcripts_dir = project_root / "data" / "raw" / "transcripts"
output_path = project_root / "data" / "processed" / "documents.json"
books_dir = project_root / "data" / "raw" / "books"
documents = []

#sort the files so the documents show up in the same order each run
for transcript_path in sorted(transcripts_dir.glob("*.txt")):
    #read the transcript and keep its line breaks for the cleaning step
    text = transcript_path.read_text(encoding="utf-8-sig")

    #week 2 postings use document ids to tell us which documents contain a term
    #use the file name for a repeatable id and keep the source for the search results
    document = {
        "doc_id": f"transcript_{transcript_path.stem}",
        "course": "CS410",
        "doc_type": "transcript",
        "title": transcript_path.stem.replace("_", " ").title(),
        "source_file": transcript_path.name,
        "text": text,
    }
    documents.append(document)
for pdf_path in sorted(books_dir.glob("*.pdf")):
    pages = []

    #read one page at a time and keep empty pages in their original spots
    with pymupdf.open(pdf_path) as pdf:
        for page in pdf:
            pages.append(page.get_text(sort=True))

    #mark the page breaks so the chunker can keep track of page numbers
    text = "\f".join(pages)

    document = {
        "doc_id": f"pdf_{pdf_path.stem}",
        "course": "CS410",
        "doc_type": "pdf",
        "title": pdf_path.stem.replace("_", " ").title(),
        "source_file": pdf_path.name,
        "text": text,
    }
    #save the transcripts and pdfs in one file for the cleaning step
    documents.append(document)

#save all the transcripts in one file for the cleaning step
output_path.parent.mkdir(parents=True, exist_ok=True)
with output_path.open("w", encoding="utf-8") as output_file:
    json.dump(documents, output_file, ensure_ascii=False, indent=2)

print(f"saved {len(documents)} documents to data/processed/documents.json")