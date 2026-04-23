
# CONFIG.PY — ENVIRONMENT VARIABLES AND SETTINGS

from pydantic_settings import BaseSettings
from functools import lru_cache
from pathlib import Path


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    Attributes:
        anthropic_api_key: Anthropic API key for Claude calls
        chroma_persist_dir: Directory where ChromaDB stores embeddings
        log_dir: Directory where application logs are written
        embedding_model: Sentence transformer model for RAG embeddings
        retrieval_top_k: Number of similar tickets to retrieve
        model_path: Path to the saved ML classifier
        vectorizer_path: Path to the saved TF-IDF vectorizer
        labeling_config_path: Path to the labeling rules config
    """
    
    anthropic_api_key: str
    chroma_persist_dir: str = "../chroma_db"
    log_dir: str = "../logs"
    embedding_model: str = "all-MiniLM-L6-v2"
    retrieval_top_k: int = 5
    model_path: str = "../models/priority_model.joblib"
    vectorizer_path: str = "../models/tfidf_vectorizer.joblib"
    labeling_config_path: str = "../models/labeling_config.joblib"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    """
    Return a cached Settings object.
    
    The @lru_cache decorator ensures settings are loaded only once,
    even if this function is called multiple times.
    """
    return Settings()