"""
ChromaDB vector store for course embeddings.
Handles storage and similarity search.
"""

import chromadb
import gc
from sqlalchemy.orm import Session
from models import Course
from embeddings import get_model, generate_query_embedding, safe_encode
from config import get_settings

settings = get_settings()

_chroma_client = None
_collection = None


def get_collection():
    global _chroma_client, _collection
    if _chroma_client is None:
        _chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
    if _collection is None:
        _collection = _chroma_client.get_or_create_collection(
            name="nyu_courses",
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def embed_all_courses(db: Session, batch_size: int = 128, progress_callback=None) -> dict:
    """Embed all un-embedded courses and store in ChromaDB."""
    courses = db.query(Course).filter(Course.embedded == False).all()
    collection = get_collection()
    model = get_model()

    total = len(courses)
    embedded_count = 0

    # Use a smaller internal encode batch_size to reduce peak memory (esp. on MPS)
    encode_batch_size = 16 if settings.EMBEDDING_DEVICE == "mps" else 32

    for i in range(0, total, batch_size):
        batch = courses[i : i + batch_size]

        texts = [f"search_document: {c.code} {c.name}. {c.description}" for c in batch]
        try:
            embeddings = safe_encode(
                model,
                texts,
                show_progress_bar=False,
                batch_size=encode_batch_size,
            ).tolist()
        except Exception:
            # If something still went wrong (e.g. MPS OOM), try again with smaller encode batches.
            encode_batch_size = max(4, encode_batch_size // 2)
            embeddings = safe_encode(
                model,
                texts,
                show_progress_bar=False,
                batch_size=encode_batch_size,
            ).tolist()

        ids = [str(c.id) for c in batch]
        metadatas = [
            {
                "code": c.code,
                "name": c.name,
                "department": c.department or "",
                "credits": c.credits or "",
            }
            for c in batch
        ]
        documents = [f"{c.code} {c.name}. {c.description}" for c in batch]

        collection.upsert(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=documents,
        )

        # Help the Python/Metal allocator release memory between batches.
        del embeddings
        gc.collect()
        try:
            import torch

            if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
                torch.mps.empty_cache()
        except Exception:
            pass

        for c in batch:
            c.embedded = True
        db.commit()

        embedded_count += len(batch)
        if progress_callback:
            progress_callback(embedded_count, total)

    return {"total": total, "embedded": embedded_count}


def search_courses(query: str, n_results: int = 20) -> list[dict]:
    """Search courses by semantic similarity."""
    collection = get_collection()
    query_embedding = generate_query_embedding(query)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        include=["metadatas", "documents", "distances"],
    )

    courses = []
    if results and results["ids"] and results["ids"][0]:
        for i, course_id in enumerate(results["ids"][0]):
            courses.append({
                "id": int(course_id),
                "code": results["metadatas"][0][i].get("code", ""),
                "name": results["metadatas"][0][i].get("name", ""),
                "department": results["metadatas"][0][i].get("department", ""),
                "credits": results["metadatas"][0][i].get("credits", ""),
                "document": results["documents"][0][i] if results["documents"] else "",
                "distance": results["distances"][0][i] if results["distances"] else 0,
            })

    return courses
