from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=PROJECT_ROOT / '.env', extra='ignore')

    gemini_api_key: str = ''
    gemini_embedding_model: str = 'gemini-embedding-001'
    gemini_generation_model: str = 'gemini-3.5-flash-lite'
    backend_host: str = '127.0.0.1'
    backend_port: int = 8000
    frontend_port: int = 5173
    documents_dir: str = 'documents'
    chroma_dir: str = 'storage/chroma'
    sqlite_db_path: str = 'storage/database/rag.db'
    chunk_size: int = 900
    chunk_overlap: int = 150
    semantic_top_k: int = 8
    keyword_top_k: int = 8
    rrf_k: int = 60
    relevance_threshold: float = 0.45
    max_context_chunks: int = 5
    ocr_language: str = 'ara'
    ocr_dpi: int = 300

    def path(self, value: str) -> Path:
        path = Path(value)
        return path if path.is_absolute() else PROJECT_ROOT / path

settings = Settings()
