"""The real API, SQLite migrations, FSRS cards and inline SymPy verifier."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from notebook_tutor.db import study

ROOT = "algebra.linear"
SESSIONS = "/api/v1/sessions"


def board(client):
    return client.get("/api/v1/study").json()


def start(client, skill=ROOT, mode="practice"):
    response = client.post(SESSIONS, json={"skill_id": skill, "mode": mode})
    assert response.status_code == 201, response.text
    return f"{SESSIONS}/{response.json()['id']}"


def step(client, url, latex):
    response = client.post(url + "/steps", json={"latex": latex})
    assert response.status_code == 200, response.text
    return response.json()["verdict"]


def submit(client, url, phase, covered):
    return client.post(
        url + "/phases", json={"phase": phase, "answer": "Submitted.", "covered": covered}
    )


@pytest.fixture
def advance(monkeypatch):
    now = datetime(2026, 1, 1, tzinfo=UTC)
    monkeypatch.setattr(study, "utcnow", lambda: now)

    def tick(**delta):
        nonlocal now
        now += timedelta(**delta)

    return tick


def test_restating_the_problem_does_not_earn_credit(client):
    url = start(client)
    problem = client.get(url).json()["problem"]
    assert step(client, url, problem["expression"]) == "correct"
    assert step(client, url, "2x=4") == "correct"
    assert step(client, url, "x=2x-2") == "correct"
    assert step(client, url, "???") == "unparseable"
    assert board(client)["skills"][0]["due_at"] is None
    assert step(client, url, "x=2") == "correct"
    assert board(client)["skills"][0]["mastery"] == 1
    assert [s["index"] for s in client.get(url).json()["steps"]] == list(range(5))


def test_spaced_mastery_and_due_queue(client, advance):
    assert not board(client)["skills"][1]["unlocked"]
    assert client.post(SESSIONS, json={"skill_id": "algebra.fractions"}).status_code == 422
    url = start(client)
    advance(minutes=2)
    assert step(client, url, "x=2") == "correct"
    assert board(client)["weekly_minutes"] == 2
    due = board(client)["skills"][0]["due_at"]
    assert step(client, url, "x=2") == "correct"
    assert board(client)["skills"][0]["due_at"] == due
    assert step(client, start(client), "x=3") == "correct"
    assert not board(client)["skills"][1]["unlocked"]
    advance(days=30)
    assert ROOT in board(client)["review_ids"]
    assert step(client, start(client, mode="review"), "x=2") == "correct"
    assert ROOT not in board(client)["review_ids"]
    assert board(client)["skills"][1]["unlocked"]
    assert client.post(url + "/end").status_code == 204


def test_placement_stops_on_a_miss_and_cannot_use_hints(client):
    url = start(client, mode="placement")
    assert client.get(url).json()["hints"] == []
    assert client.post(url + "/hints").status_code == 422
    assert client.post(url + "/steps", json={"latex": "x=2", "hint_level": 1}).status_code == 422
    assert step(client, url, "x=42") == "incorrect"
    assert step(client, url, "x=2") == "correct"
    assert board(client)["placement_id"] is None
    assert client.post(SESSIONS, json={"mode": "placement", "skill_id": ROOT}).status_code == 422
    assert not board(client)["skills"][1]["unlocked"]


def test_two_distinct_placement_passes_and_remediation(client):
    url = start(client, mode="placement")
    assert step(client, url, "x=2") == "correct"
    assert step(client, url, "x=2") == "correct"
    assert board(client)["placement_id"] == ROOT
    url = start(client, mode="placement")
    assert client.get(url).json()["difficulty"] == 3
    assert step(client, url, "x=9") == "correct"
    assert board(client)["placement_id"] == "algebra.fractions"
    url = start(client, "algebra.fractions")
    for _ in range(2):
        assert step(client, url, "x=0") == "incorrect"
    assert client.get(url).json()["remediation_id"] == ROOT


def test_hints_persist_and_limit_credit(client):
    url = start(client)
    assert client.get(url).json()["hints"] == []
    assert client.post(url + "/steps", json={"latex": "x=2", "hint_level": 3}).status_code == 422
    for level in range(1, 4):
        hint = client.post(url + "/hints").json()
        assert hint["hint_level"] == level
        assert len(client.get(url).json()["hints"]) == level
        assert client.get(url).json()["hint_level"] == level
    assert client.post(url + "/hints").status_code == 422
    assert hint["hint"] == "x=2"
    assert step(client, url, hint["hint"]) == "correct"
    assert board(client)["skills"][0]["mastery"] == 0.25


def test_phase_evidence_and_review_interval(client, advance):
    url = start(client)
    assert submit(client, url, "claim", [True]).status_code == 422
    assert submit(client, url, "claim", ["true", True]).status_code == 422
    assert submit(client, url, "claim", [True, True]).json() == {"score": 1}
    assert submit(client, url, "code", [True]).json() == {"score": 1}
    assert not board(client)["skills"][0]["mastery"]
    step(client, url, "x=2")
    previous = board(client)["skills"][0]["due_at"]
    advance(minutes=2)
    assert submit(client, url, "defense1", [False, False]).json()["score"] == 0
    assert board(client)["skills"][0]["due_at"] < previous
    assert submit(client, url, "defense1", [True, True]).json()["score"] == 1
    assert client.get(url).json()["phases"]["defense1"] == 1


def test_qualifying_cycle(client, advance):
    for answer in ("x=2", "x=9"):
        step(client, start(client, mode="placement"), answer)
    for skill, answer in [
        ("algebra.fractions", "x=4"),
        ("algebra.function_composition", "x=0,x=-4"),
    ]:
        advance(days=1)
        step(client, start(client, skill), answer)
    assert board(client)["exam_ids"] == []
    advance(days=34)
    assert len(board(client)["exam_ids"]) == 3
    url = start(client, mode="exam")
    assert client.post(url + "/hints").status_code == 422
    assert submit(client, url, "defense1", [True, True]).status_code == 422
    exam = client.get(url).json()
    assert {"concept", "example", "claim", "defense"}.isdisjoint(exam)
    assert "code" in exam and "(x-2)/3" not in exam["code"]["tests"]
    step(client, url, "x=2")
    assert ROOT in board(client)["exam_ids"]
    assert submit(client, url, "code", [False]).json() == {"score": 0}
    assert ROOT in board(client)["exam_ids"]
    assert submit(client, url, "code", [True]).status_code == 200
    assert ROOT not in board(client)["exam_ids"]
    assert len(board(client)["exam_ids"]) == 2


def test_history_and_invalid_requests(client, advance):
    urls = [start(client) for _ in range(10)]
    assert (
        client.get(SESSIONS + "?offset=8&limit=2").json()["items"][0]["id"]
        == urls[1].split("/")[-1]
    )
    assert client.get(SESSIONS + "?offset=10").json() == {"items": [], "total": 10}
    assert client.get(SESSIONS + "?limit=0").status_code == 422
    assert client.get(f"{SESSIONS}/{uuid4()}").status_code == 404
    assert client.post(SESSIONS, json={"skill_id": "unknown"}).status_code == 404
    assert client.post(SESSIONS, json={"skill_id": ROOT, "mode": "exam"}).status_code == 422


def test_resume_only_counts_recent_activity(client, advance):
    url = start(client)
    advance(minutes=3)
    step(client, url, "x=2")
    assert board(client)["weekly_minutes"] == 3
    advance(days=8)
    step(client, url, "x=2")
    assert board(client)["weekly_minutes"] == 0
    advance(minutes=1)
    client.post(url + "/end")
    assert board(client)["weekly_minutes"] == 1


def test_placement_failure_can_be_cleared_through_spaced_practice(client, advance):
    url = start(client, mode="placement")
    assert start(client, mode="placement") == url
    assert submit(client, url, "code", [True]).status_code == 422
    step(client, url, "x=1")
    assert board(client)["placement_id"] is None
    step(client, start(client), "x=2")
    advance(days=1)
    step(client, start(client), "x=3")
    assert board(client)["placement_id"] == "algebra.fractions"
    step(client, start(client, "algebra.fractions", "placement"), "x=0")
    assert board(client)["placement_id"] == "algebra.function_composition"


def test_placement_hides_guidance_and_computed_roots(client):
    session = client.post(SESSIONS, json={"skill_id": ROOT, "mode": "placement"}).json()
    url = SESSIONS + "/" + session["id"]
    assert {"concept", "example", "claim", "defense", "code"}.isdisjoint(session)
    assert client.get(url).json() == session
    checked = client.post(url + "/steps", json={"latex": "2x=4"}).json()
    assert checked["verdict"] == "correct"
    assert checked["parsed_latex"] is None
    assert checked["parsed_srepr"] is None
    assert checked["counterexample"] is None
    assert client.get(url).json()["steps"] == [checked]


def test_a_later_phase_pass_cannot_backdate_the_mastery_clock(client, advance):
    url = start(client)
    submit(client, url, "code", [False])
    step(client, url, "x=2")
    assert board(client)["skills"][0]["mastery"] < 0.8
    advance(days=1)
    submit(client, url, "code", [True])
    step(client, start(client), "x=3")
    assert not board(client)["skills"][0]["mastered"]
    advance(days=1)
    step(client, start(client), "x=4")
    assert board(client)["skills"][0]["mastered"]


def test_placement_distinguishes_equivalence_from_completion_after_reload(client):
    url = start(client, mode="placement")
    for latex, final in [("2x=4", False), ("x=2", True)]:
        checked = client.post(url + "/steps", json={"latex": latex}).json()
        assert checked["verdict"] == "correct"
        assert checked["is_final"] is final
        assert client.get(url).json()["steps"][-1] == checked
