from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "NEXORA AI"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = True
    api_v1_prefix: str = "/api/v1"

    database_host: str = "localhost"
    database_port: int = 5432
    database_name: str = "nexora_ai"
    database_user: str = "nexora_app"
    database_password: SecretStr = SecretStr("")

    jwt_secret_key: SecretStr = SecretStr("")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    dataset_storage_dir: str = "uploads/datasets"
    max_dataset_size_mb: int = 50
    allowed_dataset_extensions: list[str] = ["csv", "xlsx", "xls"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="NEXORA_",
        extra="ignore",
    )


settings = Settings()