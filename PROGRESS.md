# NYU Course Semantic Search — Implementation Progress

## Phase 1: Project Setup
- [x] Initialize project structure (backend + frontend)
- [x] Create `.gitignore`
- [x] Set up Python virtual environment & dependencies
- [x] Set up React + Vite frontend scaffold

## Phase 2: Course Scraping
- [x] Scrape all courses from https://bulletins.nyu.edu/courses/
- [x] Parse course code, name, and description
- [x] Store scraped courses in SQLite database
- [x] Build semester-code utilities (Jan/Spring/Summer/Fall)

## Phase 3: Embedding Pipeline
- [x] Integrate Nomic embedding model (`nomic-embed-text-v1.5`) via sentence-transformers
- [x] Embed all course texts (name + description)
- [x] Store embeddings in ChromaDB for vector similarity search

## Phase 4: Backend API (FastAPI)
- [x] `/api/scrape` — trigger course scraping
- [x] `/api/embed` — trigger embedding pipeline
- [x] `/api/search` — semantic search endpoint (query → ranked courses)
- [x] `/api/courses/{id}/details` — real-time class-search details (tries multiple semesters)
- [x] `/api/auth/register` & `/api/auth/login` — user authentication (JWT)
- [x] `/api/saved` — CRUD for saved/planned courses per user
- [x] `/api/vote` — thumbs-up relevance tracking per (user, query, course)

## Phase 5: Frontend (React + Vite)
- [x] Landing / search page with search bar
- [x] Search results list with course cards
- [x] Course detail modal with real-time class-search data
- [x] Thumbs-up button on each result card
- [x] User registration & login pages
- [x] Saved/planned courses dashboard
- [x] Responsive, modern UI (Tailwind CSS)

## Phase 6: Integration & Polish
- [x] End-to-end flow: scrape → embed → search → view details → save/vote
- [x] Error handling and loading states (search + details modal)
- [ ] README with setup & usage instructions
