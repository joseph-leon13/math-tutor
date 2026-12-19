import sqlite3
from contextlib import closing

import pytest

from notebook_tutor.db.archive import copy_study


def test_online_snapshot_and_restore(client, tmp_path):
    source = client.app.state.settings.database_path
    target = tmp_path / "copy.db"
    restored = tmp_path / "restored.db"
    with closing(sqlite3.connect(source)) as db:
        db.execute("PRAGMA journal_mode=WAL")
        session = client.post("/api/v1/sessions", json={"skill_id": "algebra.linear"}).json()
        client.post("/api/v1/sessions/" + session["id"] + "/steps", json={"latex": "x=2"})
        copy_study(source, target)
    copy_study(target, restored)
    with closing(sqlite3.connect(restored)) as db:
        assert db.execute("SELECT latex FROM attempts").fetchall() == [("x=2",)]
    assert restored.stat().st_mode & 0o077 == 0
    with pytest.raises(FileExistsError):
        copy_study(target, source)


def test_reject_other_database(tmp_path):
    src = tmp_path / "empty.sqlite3"
    sqlite3.connect(src).close()
    dest = tmp_path / "new.sqlite3"
    with pytest.raises(ValueError):
        copy_study(src, dest)
    assert not dest.exists()
