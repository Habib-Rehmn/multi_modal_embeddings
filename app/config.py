from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "MultiModal RAG Studio"
    app_env: str = "development"

    gemini_api_key: str
    gemini_embed_model: str = "gemini-embedding-2"
    gemini_llm_model: str = "gemini-3.5-flash"

    chroma_host: str = "localhost"
    chroma_port: int = 8001
    chroma_collection: str = "multimodal_rag_studio"

    embedding_dim: int = 768

    sqlite_url: str = "sqlite:///./data/app.db"

    upload_dir: Path = Path("./data/uploads")
    processed_dir: Path = Path("./data/processed")
    thumbnail_dir: Path = Path("./data/thumbnails")

    text_chunk_size: int = 1400
    text_chunk_overlap: int = 250

    audio_segment_seconds: int = 150
    video_segment_seconds: int = 60

    top_k_default: int = 8
    min_relevance_score: float = 0.60
    max_upload_mb: int = 200

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()


def ensure_directories() -> None:
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.processed_dir.mkdir(parents=True, exist_ok=True)
    settings.thumbnail_dir.mkdir(parents=True, exist_ok=True)
