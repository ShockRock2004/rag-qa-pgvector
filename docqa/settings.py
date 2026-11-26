import os
from dataclasses import dataclass, fields


@dataclass
class Settings:
    db_dir: str = "chroma_db"
    collection: str = "docs"
    embed_model: str = "models/instructor-xl"   # made by tools/convert_model.py
    embed_device: str = "cpu"
    llm_model: str = "gemma3:4b"
    ollama_url: str = "http://localhost:11434"
    chunk_size: int = 800
    chunk_overlap: int = 120
    top_k: int = 4
    min_score: float = 0.58


def load_settings() -> Settings:
    """Defaults, overridden by DOCQA_* environment variables (e.g. DOCQA_TOP_K=6)."""
    s = Settings()
    for f in fields(s):
        value = os.environ.get(f"DOCQA_{f.name.upper()}")
        if value is not None:
            setattr(s, f.name, type(getattr(s, f.name))(value))
    return s
