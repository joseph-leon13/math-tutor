"""Persist only machine IDs, priority and switches. Configuration owns endpoints."""

import asyncio
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import NamedTuple

from notebook_tutor.router import RouterPolicy


class Preference(NamedTuple):
    backend_id: str
    enabled: bool
    away_for_repair: bool


def _load(path: Path) -> list[Preference]:
    with closing(sqlite3.connect(path)) as db:
        return [
            Preference(name, bool(enabled), bool(away))
            for name, enabled, away in db.execute(
                """SELECT backend_id,enabled,away_for_repair FROM compute_preferences
                   ORDER BY position"""
            )
        ]


async def restore_preferences(path: Path, policy: RouterPolicy) -> None:
    """Before polling, overlay known hosts in saved order and append any new ones."""
    saved = await asyncio.to_thread(_load, path)
    current = set(policy.order())
    known = (p for p in saved if p.backend_id in current)
    for position, p in enumerate(known):
        policy.move(p.backend_id, position)
        if policy.spec(p.backend_id).has_endpoint:
            policy.set_enabled(p.backend_id, p.enabled)
            policy.set_away_for_repair(p.backend_id, p.away_for_repair)


def save_preferences(path: Path, preferences: list[Preference]) -> None:
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("DELETE FROM compute_preferences")
        db.executemany(
            """INSERT INTO compute_preferences(position,backend_id,enabled,away_for_repair)
            VALUES(?,?,?,?)""",
            ((i, *p) for i, p in enumerate(preferences)),
        )
