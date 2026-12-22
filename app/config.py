from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Lê as configurações do ambiente ou do arquivo .env."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    database_url: str
    jwt_secret: str = Field(min_length=32)
    jwt_minutos: int = Field(default=60, gt=0)

    @field_validator("database_url")
    @classmethod
    def _usar_psycopg(cls, url: str) -> str:
        """Servidores costumam dar o endereço como postgres://, que o SQLAlchemy não aceita."""
        for prefixo in ("postgres://", "postgresql://"):
            if url.startswith(prefixo):
                return "postgresql+psycopg://" + url.removeprefix(prefixo)
        return url


settings = Settings()
