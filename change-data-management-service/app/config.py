from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Postgres connection
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5433/change_database"
    SYNC_DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5433/change_database"

    # Iventory url
    INVENTORY_HOST: str = "localhost"
    INVENTORY_PORT: str = "8000"



settings = Settings()
