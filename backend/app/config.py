from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./haber_takip.db"
    seed_demo_data: bool = True
    cors_origins: str = "http://localhost:5173"


settings = Settings()
