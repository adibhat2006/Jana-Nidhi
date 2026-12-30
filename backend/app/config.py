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

    env: str = "development"
    database_url: str = "sqlite:///./jana_nidhi.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    jwt_secret: str = ""
    jwt_expire_minutes: int = 60
    admin_email: str = ""
    admin_password: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "noreply@jana-nidhi.local"
    smtp_from_email: str = ""
    email_enabled: bool = False
    sms_enabled: bool = False
    sms_provider: str = "console"
    sms_api_key: str = ""
    sms_sender_id: str = "JNIDHI"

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
