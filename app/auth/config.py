from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DB_URL:str = "postgresql+asyncpg://user:password@db:5432/mydb"

    class Config:
        env_file = ".env"

settings = Settings()
