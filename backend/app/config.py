"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict

SUPPORTED_LANGUAGES: tuple[str, ...] = ("en", "kn", "hi")


def pick_localized(
    lang: str, en_value: str | None, kn_value: str | None = None
) -> str | None:
    """Return localized text for `lang`, falling back to English when unavailable."""
    if lang == "kn" and kn_value:
        return kn_value
    return en_value


class Settings(BaseSettings):
    """Runtime settings for the Jana-Nidhi backend."""

    database_url: str = "sqlite:///./jana_nidhi.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    jwt_secret: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> list[str]:
        """Return parsed list of allowed CORS origins."""
        return [
            origin.strip() for origin in self.cors_origins.split(",") if origin.strip()
        ]


settings = Settings()
