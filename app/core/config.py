from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
from dotenv import load_dotenv
load_dotenv()
import os

class Settings(BaseSettings):
    PROJECT_NAME: str = "Tianshani API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    ALLOWED_HOSTS: List[str] = ["*"]
    
    OPENAI_API_KEY: str = "your-api-key"
    google_api_key: str = os.getenv("google_api_key")
    
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

settings = Settings()
