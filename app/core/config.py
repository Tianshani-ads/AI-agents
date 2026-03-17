from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "Tianshani API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    ALLOWED_HOSTS: List[str] = ["*"]
    
    OPENAI_API_KEY: str = "your-api-key"
    
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

settings = Settings()
