from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./nyu_courses.db"
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    SECRET_KEY: str = "change-me-in-production-use-a-real-secret"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours
    EMBEDDING_MODEL: str = "nomic-ai/nomic-embed-text-v1.5"
    # For Apple Silicon, SentenceTransformers may pick MPS automatically and can OOM.
    # Set to "cpu" to be safest, or "mps" to try GPU acceleration.
    EMBEDDING_DEVICE: str = "cpu"
    NYU_BULLETIN_URL: str = "https://bulletins.nyu.edu/courses/"
    NYU_CLASS_SEARCH_URL: str = "https://bulletins.nyu.edu/class-search/"

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
