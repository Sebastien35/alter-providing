from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    ollama_url: str = "http://ollama:11434"
    # Comma-separated list of valid API keys
    api_keys: list[str] = ["dev-key-1", "dev-key-2"]
    # Requests per minute per key (0 = unlimited)
    rate_limit_rpm: int = 0


def get_settings() -> Settings:
    return Settings()
