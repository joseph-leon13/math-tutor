"""Run Alembic migrations programmatically: `tutor-migrate` (CLI) or `upgrade(url)`."""

from pathlib import Path

from alembic import command
from alembic.config import Config

from notebook_tutor.core.config import get_settings

MIGRATIONS_DIR = Path(__file__).parent / "migrations"


def upgrade(database_url: str, revision: str = "head") -> None:
    """Apply migrations up to `revision`; creates the SQLite file (and its folder) if missing."""
    if database_url.startswith("sqlite:///"):
        Path(database_url.removeprefix("sqlite:///")).parent.mkdir(parents=True, exist_ok=True)
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIR))
    config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))
    command.upgrade(config, revision)


def main() -> None:
    """Console-script entry point: migrate the database named in settings."""
    settings = get_settings()
    upgrade(settings.database_url)
    print(f"database up to date: {settings.database_path}")
