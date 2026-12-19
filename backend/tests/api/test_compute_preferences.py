"""Persist controls across fresh app instances without persisting endpoint configuration."""

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

import pytest
from fastapi.testclient import TestClient

from notebook_tutor.container import create_app, default_backend_specs
from notebook_tutor.db.compute import restore_preferences
from notebook_tutor.router import RouterPolicy
from notebook_tutor.runner import InlineRunner

URL = "/api/v1/backends"


def _client(settings):
    return TestClient(create_app(settings, check_runner=InlineRunner(), start_poller=False))


def _preferences(client):
    return [
        (m["id"], m["enabled"], m["away_for_repair"]) for m in client.get(URL).json()["backends"]
    ]


def test_restart_restores_order_and_flags_but_uses_current_configuration(settings):
    with _client(settings) as client:
        assert client.patch(URL + "/desktop", json={"order": 0, "away_for_repair": True}).is_success
        assert client.patch(URL + "/spark", json={"enabled": False}).is_success
    settings.desktop_tutor_base_url = "http://replacement.invalid"
    with _client(settings) as restarted:
        assert _preferences(restarted) == [("desktop", True, True), ("spark", False, False)]
        assert restarted.app.state.policy.pollable() == []
        listing = restarted.get(URL).json()["backends"]
        assert listing[0]["endpoints"]["tutor"]["base_url"] == settings.desktop_tutor_base_url
    with closing(sqlite3.connect(settings.database_path)) as db:
        rows = db.execute("SELECT * FROM compute_preferences").fetchall()
        assert rows == [("desktop", 0, 1, 1), ("spark", 1, 0, 0)]


def test_invalid_combination_cannot_disable_or_move_a_machine(settings):
    with _client(settings) as client:
        original = _preferences(client)
        invalid = client.patch(
            URL + "/spark", json={"enabled": False, "away_for_repair": True, "order": 9}
        )
        assert invalid.status_code == 422
        assert _preferences(client) == original
    with _client(settings) as restarted:
        assert _preferences(restarted) == original


def test_failed_write_rolls_back_both_database_and_policy(settings):
    with _client(settings) as client:
        assert client.patch(URL + "/desktop", json={"order": 0}).is_success
        original = _preferences(client)
        with closing(sqlite3.connect(settings.database_path)) as db:
            db.execute("""CREATE TRIGGER fail_save BEFORE INSERT ON compute_preferences
                BEGIN SELECT raise(ABORT,'simulated persistence error'); END""")
        with pytest.raises(sqlite3.IntegrityError, match="simulated persistence error"):
            client.patch(URL + "/spark", json={"away_for_repair": True, "order": 0})
        assert _preferences(client) == original
    with _client(settings) as restarted:
        assert _preferences(restarted) == original


async def test_unconfigured_and_removed_hosts_are_not_reactivated(settings):
    with _client(settings) as client:
        assert client.patch(URL + "/desktop", json={"order": 0, "away_for_repair": True}).is_success
    settings.desktop_tutor_base_url = None
    settings.desktop_ocr_base_url = None
    with _client(settings) as restarted:
        assert _preferences(restarted)[0] == ("desktop", False, False)
    policy = RouterPolicy(default_backend_specs(settings)[:1], clock=lambda: 0)
    await restore_preferences(settings.database_path, policy)
    assert policy.order() == ["spark"]


def test_concurrent_edits_are_merged(settings):
    with _client(settings) as client, ThreadPoolExecutor(max_workers=2) as pool:
        edits = [
            pool.submit(client.patch, URL + "/spark", json={"enabled": False}),
            pool.submit(client.patch, URL + "/desktop", json={"order": 0}),
        ]
        assert all(f.result().is_success for f in edits)
    with _client(settings) as restarted:
        assert _preferences(restarted) == [("desktop", True, False), ("spark", False, False)]
