from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Postgres connection
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/vietful"
    SYNC_DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/vietful"



settings = Settings()
