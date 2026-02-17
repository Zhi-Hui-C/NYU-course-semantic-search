"""
NYU Course Semantic Search — FastAPI Application
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routes import router

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="NYU Course Semantic Search",
    description="Semantic search for NYU courses using Nomic embeddings",
    version="1.0.0",
)

# CORS — allow the frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
def root():
    return {"message": "NYU Course Semantic Search API", "docs": "/docs"}
