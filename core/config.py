from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from typing import List


abs_path = Path(__file__).resolve().parents[1]

class Settings (BaseSettings):
    
    OPENAI_API_KEY: str
    OLLAMA_BASE_MODEL: str
    QDRANT_BASE_URL: str
    file_path: List[str]
    tavily_api_key: str
    
    
    
    model_config = SettingsConfigDict(
        env_file=f"{abs_path}/.env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    
settings = Settings()