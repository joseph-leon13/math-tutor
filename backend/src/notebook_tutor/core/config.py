"""Service settings (env prefix TUTOR_).

Precedence: init args > `.env` file > process environment. The `.env` file deliberately beats the
shell (same intent as `load_dotenv(override=True)`): a stray variable in ~/.bashrc must never
silently win over the project's own configuration. No credential has a default.
"""

from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
)

BACKEND_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="TUTOR_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        env_ignore_empty=True,
        hide_input_in_errors=True,
    )

    log_level: str = "INFO"
    database_path: Path = BACKEND_ROOT / "data" / "tutor.sqlite3"
    # Built SPA served at `/` when this directory exists.
    frontend_dist_dir: Path = BACKEND_ROOT.parent / "frontend" / "dist"

    # Model backends (ADR 0002). One process serves one model, so each machine has one endpoint
    # per role (tutor, ocr). A URL left empty keeps that endpoint listed but never used; no default
    # points anywhere. `backends_config_path` (YAML) replaces these two default entries.
    backends_config_path: Path | None = None
    spark_tutor_base_url: str | None = None  # e.g. http://spark.taile769f6.ts.net:8000/v1
    spark_tutor_model: str = "mistral-5-nano"  # the id GET /models must report
    spark_ocr_base_url: str | None = None  # e.g. http://spark.taile769f6.ts.net:8001/v1
    spark_ocr_model: str = "paddleocr-vl-1.8"
    spark_api_key: SecretStr | None = None  # one key per machine, shared by both endpoints
    desktop_tutor_base_url: str | None = None  # e.g. http://archlinux.taile769f6.ts.net:8080/v1
    desktop_tutor_model: str = "gemma-4-12b-it"
    desktop_ocr_base_url: str | None = None  # e.g. http://archlinux.taile769f6.ts.net:8081/v1
    desktop_ocr_model: str = "paddleocr-vl-1.8"
    desktop_api_key: SecretStr | None = None

    # Router policy (HANDOFF "Router rules").
    health_poll_seconds: float = Field(default=5.0, gt=0)
    health_probe_timeout_seconds: float = Field(default=3.0, gt=0)
    down_after_seconds: float = Field(default=10.0, gt=0)
    model_timeout_seconds: float = Field(default=60.0, gt=0)
    # Room for a tutor model that thinks before it answers. Added to the length of each answer.
    tutor_thinking_tokens: int = Field(default=1500, ge=0)

    # Verifier sandbox (ADR 0003 + hostile-input guard).
    verifier_sandbox: bool = True
    verifier_step_timeout_seconds: float = Field(default=8.0, gt=0)
    verifier_total_budget_seconds: float = Field(default=30.0, gt=0)

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return (init_settings, dotenv_settings, env_settings, file_secret_settings)

    @property
    def database_url(self) -> str:
        return f"sqlite:///{self.database_path}"


@lru_cache
def get_settings() -> Settings:
    """Process-wide settings (tests build their own and pass them to create_app)."""
    return Settings()
