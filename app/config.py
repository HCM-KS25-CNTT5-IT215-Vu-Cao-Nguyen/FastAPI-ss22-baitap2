from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    MEDCARE_SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 20
    DATABASE_URL: str = "sqlite:///./medcare.db"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
