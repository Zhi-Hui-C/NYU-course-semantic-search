"""Embedding functions using Nomic embedding model via sentence-transformers."""

from sentence_transformers import SentenceTransformer
from config import get_settings

settings = get_settings()

_model = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        print("Loading Nomic Embed Text v1.5 model...")
        # device="cpu" avoids Apple MPS OOM crashes; can be overridden via .env
        _model = SentenceTransformer(
            settings.EMBEDDING_MODEL,
            trust_remote_code=True,
            device=settings.EMBEDDING_DEVICE,
        )
    return _model


def _looks_like_mps_oom(err: BaseException) -> bool:
    msg = str(err).lower()
    return (
        "insufficient memory" in msg
        or "outofmemory" in msg
        or "out of memory" in msg
        or "iogpucommandbuffercallbackerroroutofmemory" in msg
        or "mps" in msg and "memory" in msg
    )


def safe_encode(model: SentenceTransformer, texts, **kwargs):
    """Encode with automatic fallback to CPU if MPS runs out of memory."""
    try:
        return model.encode(texts, **kwargs)
    except Exception as e:
        if settings.EMBEDDING_DEVICE == "mps" and _looks_like_mps_oom(e):
            print("MPS ran out of memory — falling back to CPU for the rest of this run...")
            model.to("cpu")
            return model.encode(texts, **kwargs)
        raise


def generate_embedding(text: str):
    """Generate embedding for a document text."""
    model = get_model()
    return safe_encode(model, f"search_document: {text}").tolist()


def generate_query_embedding(text: str):
    """Generate embedding for a search query."""
    model = get_model()
    return safe_encode(model, f"search_query: {text}").tolist()
