# App settings, loaded from environment variables / .env via pydantic-settings.
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    api_key_hash: str
    postgres_user: str
    postgres_password: str
    postgres_db: str
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    @property
    def database_url(self) -> URL:
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.postgres_user, 
            password=self.postgres_password, 
            port=self.postgres_port, 
            database=self.postgres_db,
            host=self.postgres_host,
        )

settings = Settings()