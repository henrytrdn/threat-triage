# App settings, loaded from environment variables / .env via pydantic-settings.
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    api_key_hash: str

settings = Settings()