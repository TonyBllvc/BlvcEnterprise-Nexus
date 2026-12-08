from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="NEXUS_", extra="ignore")

    postgres_host: str = Field(default="127.0.0.1")
    postgres_port: int = Field(default=15432)
    postgres_db: str = Field(default="nexus")
    postgres_user: str = Field(default="nexus")
    postgres_password: str = Field(default="nexus-local-development")
    redis_host: str = Field(default="127.0.0.1")
    redis_port: int = Field(default=16379)
    log_level: str = Field(default="INFO")
    cors_origins: str = Field(default="http://127.0.0.1:18080")
    vision_operator_secret: str | None = Field(default=None)
    vision_raw_import_dir: str = Field(default="/var/lib/nexus/raw-imports")
    vision_max_upload_bytes: int = Field(default=10 * 1024 * 1024)
    vision_max_records: int = Field(default=10_000)

    @property
    def database_url_sync(self) -> str:
        return (
            f"postgresql+psycopg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def redis_url(self) -> str:
        return f"redis://{self.redis_host}:{self.redis_port}/0"


@lru_cache
def get_settings() -> Settings:
    return Settings()
