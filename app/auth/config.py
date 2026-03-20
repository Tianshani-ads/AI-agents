from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DB_URL:str = "postgresql+asyncpg://user:password@db:5432/mydb"
    SECRET_KEY:str = "your-secret-key-here-change-in-production"
    ALGORITHM:str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES:int = 30

    class Config:
        env_file = ".env"

settings = Settings()
