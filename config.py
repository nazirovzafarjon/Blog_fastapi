from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, loaded from environment variables or a .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./blog.db"
    secret_key: str  # required: the app will not start without it
    algorithm: str = "HS256"
    access_token_expire_days: int = 14


settings = Settings()
