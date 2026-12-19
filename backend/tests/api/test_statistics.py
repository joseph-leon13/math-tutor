"""Word problems must retain private targets and their own diagnostic sequence."""

import json
from unittest.mock import AsyncMock

import pytest

from notebook_tutor.curriculum.catalog import STATISTICS

API = "/api/v1/"
MEAN = "stats.mean"


def start(client, mode="practice", skill=MEAN):
    reply = client.post(API + "sessions", json={"mode": mode, "skill_id": skill})
    assert reply.status_code == 201
    return reply.json()


def test_course_previews_and_prerequisites(client):
    assert len(STATISTICS) == 36
    for s in STATISTICS:
        lesson = client.get(API + "statistics/lessons/" + s.id).json()
        assert lesson["id"] == s.id and lesson["example"] and lesson["explanation"]
        assert not {"problem", "answer", "predict", "hints"}.intersection(lesson)
        assert all(key.startswith("stats.") for key in s.needs)
    assert client.get(API + "statistics/lessons/algebra.linear").status_code == 404
    assert client.post(API + "sessions", json={"skill_id": "stats.ridge"}).status_code == 422


def test_stats_placement_stays_separate(client):
    for level, answer in [(1, "x=3"), (3, "x=25/2")]:
        s = start(client, "placement")
        assert s["difficulty"] == level
        path = API + "sessions/" + s["id"]
        assert s["problem"]["expression"] == "x"
        assert s["hints"] == []
        assert client.post(path + "/hints").status_code == 422
        step = client.post(path + "/steps", json={"latex": answer}).json()
        assert step["is_final"] and step["verdict"] == "correct"
    board = client.get(API + "study").json()
    assert board["placement_id"] == "algebra.linear"
    assert board["statistics_placement_id"] == "stats.median"
    assert next(s for s in board["skills"] if s["id"] == "stats.mean")["mastered"]


def test_key_stays_private_until_hint_three(client, monkeypatch):
    s = start(client)
    path = API + "sessions/" + s["id"]
    assert s["problem"]["expression"] == "x"
    assert "[4, 1, 4]" in s["prompt"]
    step = client.post(path + "/steps", json={"latex": "x=4"}).json()
    assert step["verdict"] == "incorrect"
    assert step["counterexample"] is None and step["parsed_latex"] is None
    chat = AsyncMock(return_value="How many observations are there?")
    monkeypatch.setattr(client.app.state.gateway, "chat", chat)
    assert (
        client.post(API + "tutor", json={"session_id": s["id"], "step_count": 1}).status_code == 200
    )
    context = json.loads(chat.await_args.args[1][1]["content"])
    assert context["problem"]["expression"] == "x"
    assert context["prompt"] == s["prompt"]
    for _ in range(2):
        assert client.post(path + "/hints").json()["hint"] != "x=3"
    restored = client.get(path).json()
    assert restored["problem"]["expression"] == "x"
    assert "x=3" not in json.dumps(restored)
    assert client.post(path + "/hints").json()["hint"] == "x=3"
    assert client.post(path + "/steps", json={"latex": "x=(4+1+4)/3"}).json()["is_final"]


@pytest.mark.parametrize("step", ["x=4", "x=0", "x=3/2", "x=-3"])
def test_wrong_statistics_answers_never_get_credit(client, step):
    s = start(client)
    checked = client.post(API + "sessions/" + s["id"] + "/steps", json={"latex": step}).json()
    assert checked["verdict"] == "incorrect"
    assert not checked["is_final"]
