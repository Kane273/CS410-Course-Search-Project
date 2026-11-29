# Course Search Engine

Search engine for lecture transcripts and PDF course materials.

<img width="939" height="673" alt="image" src="https://github.com/user-attachments/assets/f802e270-a380-45e0-ae17-08f798b75677" />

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
