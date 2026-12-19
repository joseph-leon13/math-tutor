"""Alembic environment: online migrations against the configured SQLite URL (no autogenerate)."""

from alembic import context
from sqlalchemy import create_engine

config = context.config
target_metadata = None


def run_migrations_online() -> None:
    engine = create_engine(config.get_main_option("sqlalchemy.url"))
    with engine.begin() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        context.run_migrations()


run_migrations_online()
