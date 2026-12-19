"""Online SQLite snapshots and non-destructive recovery to a new file."""

import argparse
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from notebook_tutor.core.config import get_settings


def copy_study(source: Path, destination: Path) -> None:
    """Never replace a live database. Publish only an intact, self-contained snapshot."""
    if destination.exists():
        raise FileExistsError(f"Choose a new file. Already exists: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as folder:
        staging = Path(folder) / "study.sqlite3"
        staging.touch(mode=0o600)
        with (
            closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as original,
            closing(sqlite3.connect(staging)) as target,
        ):
            original.backup(target)
            target.execute("PRAGMA trusted_schema=OFF")
            target.execute("PRAGMA journal_mode=DELETE")
            required = {
                "sessions",
                "mastery",
                "attempts",
                "review_queue",
                "alembic_version",
                "phase_events",
            }
            tables = {
                r[0] for r in target.execute("SELECT name FROM sqlite_master WHERE type='table'")
            }
            if not required.issubset(tables):
                raise ValueError("This file is not a Notebook Tutor study database")
            if (
                target.execute("PRAGMA integrity_check").fetchall() != [("ok",)]
                or target.execute("PRAGMA foreign_key_check").fetchone()
            ):
                raise ValueError("Database validation failed")
        os.link(staging, destination)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New SQLite file")
    parser.add_argument("--restore", type=Path, help="Recover from a trusted study backup")
    args = parser.parse_args()
    copy_study(args.restore or get_settings().database_path, args.destination)
    print(f"Verified study copy saved to {args.destination}")


if __name__ == "__main__":
    main()
