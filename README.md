# NYU Course Semantic Search

Semantic search engine for all NYU courses, powered by [Nomic embeddings](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5) and ChromaDB vector search.

## Features

- **Semantic search** — Find courses by meaning, not just keywords
- **Full NYU course catalog** — Scraped from bulletins.nyu.edu
- **Class search integration** — Direct links to NYU's class search tool with semester awareness
- **User accounts** — Register/login to save courses and plan your schedule
- **Relevance feedback** — Thumbs-up courses to track search quality
- **Admin panel** — Trigger scraping and embedding from the UI

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI, SQLAlchemy, SQLite |
| Embeddings | Nomic `nomic-embed-text-v1.5` via sentence-transformers |
| Vector DB | ChromaDB (embedded, cosine similarity) |
| Frontend | React, Vite, Tailwind CSS |
| Auth | JWT (python-jose + passlib/bcrypt) |

## Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

The API runs at http://localhost:8000 (docs at http://localhost:8000/docs).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The UI runs at http://localhost:5173 and proxies API requests to the backend.

## Usage

1. **Register** an account via the UI
2. Go to **Admin** → click **Start Scrape** to fetch all NYU courses
3. Once scraping finishes, click **Start Embedding** to generate vector embeddings
4. Go to **Search** and type natural language queries like "machine learning" or "intro to creative writing"
5. **Save** courses and **thumbs-up** relevant results