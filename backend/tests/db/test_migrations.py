"""Migrations run cleanly on an empty SQLite file and match the declared Core schema."""

import sqlalchemy as sa

from notebook_tutor.db.migrate import upgrade
from notebook_tutor.db.schema import metadata


def test_upgrade_head_creates_declared_tables_and_is_idempotent(tmp_path):
    url = f"sqlite:///{tmp_path / 'nested' / 'tutor.sqlite3'}"
    upgrade(url)
    upgrade(url)  # running again is a no-op
    inspector = sa.inspect(sa.create_engine(url))
    for table in metadata.tables.values():
        columns = {c["name"]: c for c in inspector.get_columns(table.name)}
        assert set(columns) == {c.name for c in table.columns}, table.name


def test_verdict_check_constraint_rejects_unknown_values(tmp_path):
    url = f"sqlite:///{tmp_path / 'tutor.sqlite3'}"
    upgrade(url)
    engine = sa.create_engine(url)
    insert = sa.text(
        "INSERT INTO attempts (problem_id, step_index, latex, verdict, created_at)"
        " VALUES ('p', 0, 'x', :verdict, '2026-01-01T00:00:00Z')"
    )
    with engine.begin() as connection:
        connection.execute(insert, {"verdict": "correct"})
    try:
        with engine.begin() as connection:
            connection.execute(insert, {"verdict": "maybe"})
    except sa.exc.IntegrityError:
        return
    raise AssertionError("an unknown verdict was accepted")
