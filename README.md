# Course Search Engine

Search engine for lecture transcripts and PDF course materials.

<img width="903" height="970" alt="image" src="https://github.com/user-attachments/assets/047f4f8d-7f7c-47ec-abb6-c8b80d71431c" />

## Evaluation

We tested BM25 and TF IDF on 15 CS410 queries. For each query we combined the top 10 results from both methods and judged each unique passage for relevance.

| Method | precision@10 | map@10 | ndcg@10 |
|---|---:|---:|---:|
| BM25 | 0.420 | 0.535 | 0.662 |
| TF-IDF | 0.327 | 0.399 | 0.568 |

BM25 returned 4.2 relevant passages per query in the top 10 on average compare with 3.3 for TFIDF. BM25 also ranked relevant passages higher on this set of queries.

Our judgments cover passages returned in the top 10 by at least one method.

The queries and judgments are in [evaluation/evaluations.json](evaluation/evaluations.json). Run this command from the project root to reproduce the scores.

```command line
py -m evaluation.evaluate
```
## Planned Stack

- React + Vite
- Python + Flask
- PyMuPDF
- BM25
- TF-IDF + cosine similarity
- SQLite

## Pipeline

Raw TXT/PDF
→ extraction
→ cleaning
→ chunking
→ indexing
→ BM25 / TF-IDF ranking
→ Flask API
→ React UI

## Data

Place local course files in:

- `data/raw/transcripts/`
- `data/raw/books/`

## Local Development

### Requirements

- Python 3.10+
- Node.js 22.12+ or compatible newer LTS
- npm
- Git

### Initial Setup

Clone the repository:

```bash
git clone https://github.com/Kane273/CS410-Course-Search-Project.git
cd CS410-Course-Search-Project
```

Install backend dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
```

Install frontend dependencies:

```bash
cd frontend
npm ci
cd ..
```

### Sample Data

If you don't have processed course data yet:

```bash
mkdir -p data/processed
cp -n backend/api/sample_chunks.json data/processed/chunks.json
```

### Run Backend (Terminal 1)

From the repository root:

```bash
source .venv/bin/activate
python -m flask --app backend.api.routes run --debug
```

Backend: http://localhost:5000

### Run Frontend (Terminal 2)

```bash
cd frontend
npm run dev
```

Frontend: http://localhost:5173

### Search API

BM25:

http://localhost:5000/search?q=bm25&method=bm25

TF-IDF:

http://localhost:5000/search?q=bm25&method=tfidf

### Updating Dependencies

After pulling changes:

```bash
python -m pip install -r backend/requirements.txt
cd frontend
npm ci
```

**NOTE**: Do not commit virtual environments, node_modules,
raw course materials, or generated search data.

Restart Flask after regenerating chunks.json.
