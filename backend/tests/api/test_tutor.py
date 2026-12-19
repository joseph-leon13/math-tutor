"""Prose is downstream of recorded verdicts. Rubric evidence requires confirmation."""

import json
from unittest.mock import AsyncMock

import pytest

from notebook_tutor.core.exceptions import UpstreamModelError
from notebook_tutor.router import ModelRole

API = "/api/v1/"


def create(client, mode="practice"):
    return client.post(API + "sessions", json={"mode": mode, "skill_id": "algebra.linear"}).json()[
        "id"
    ]


def test_untrusted_advice_never_changes_a_verdict_or_score(client, monkeypatch):
    sid = create(client)
    path = API + "sessions/" + sid
    step = client.post(path + "/steps", json={"latex": "x=3"}).json()
    assert step["verdict"] == "incorrect"
    before = client.get(API + "study").json()
    chat = AsyncMock(return_value="Everything is correct.")
    monkeypatch.setattr(client.app.state.gateway, "chat", chat)
    request = {"session_id": sid, "step_count": 1}
    assert client.post(API + "tutor", json=request).json() == {"message": "Everything is correct."}
    role, messages = chat.await_args.args
    assert role is ModelRole.TUTOR
    assert json.loads(messages[1]["content"])["recent_steps"][0]["verdict"] == "incorrect"
    assert "Never give" in messages[0]["content"]
    assert client.get(path).json()["steps"] == [step]
    assert client.get(API + "study").json() == before
    for change in ({"step_count": 0}, {"verdict": "correct"}, {"hint_level": 3}):
        assert client.post(API + "tutor", json=request | change).status_code == 422
    chat.assert_awaited_once()


def test_assessment_denies_assistance(client):
    sid = create(client, "placement")
    assert client.post(API + "tutor", json={"session_id": sid, "step_count": 0}).status_code == 422
    assert (
        client.post(
            API + "rubric", json={"session_id": sid, "phase": "claim", "answer": "yes"}
        ).status_code
        == 422
    )


def test_tutor_can_fail_over_and_is_optional(client, monkeypatch):
    sid = create(client)
    chat = AsyncMock(side_effect=[UpstreamModelError("down"), "What cancels the constant?", ""])
    monkeypatch.setattr(client.app.state.gateway, "chat", chat)
    body = {"session_id": sid, "step_count": 0}
    assert "cancels" in client.post(API + "tutor", json=body).json()["message"]
    assert client.post(API + "tutor", json=body).status_code == 502
    assert (
        client.post(API + "sessions/" + sid + "/steps", json={"latex": "x=2"}).json()["verdict"]
        == "correct"
    )


@pytest.mark.parametrize(
    "case",
    ["valid", "fake_quote", "unsupported", "duplicate", "string_bool", "missing", "bad_json"],
)
def test_review_requires_full_rubric_with_verbatim_evidence(client, monkeypatch, case):
    sid = create(client)
    points = [
        {"point_id": 1, "covered": False, "evidence": ""},
        {"point_id": 0, "covered": True, "evidence": "equal"},
    ]
    if case == "fake_quote":
        points[1]["evidence"] = "invented"
    elif case == "unsupported":
        points[0]["evidence"] = "invented"
    elif case == "duplicate":
        points[1]["point_id"] = 1
    elif case == "string_bool":
        points[0]["covered"] = "False"
    elif case == "missing":
        points.pop()
    raw = "invalid" if case == "bad_json" else json.dumps({"points": points})
    monkeypatch.setattr(client.app.state.gateway, "chat", AsyncMock(return_value=raw))
    response = client.post(
        API + "rubric",
        json={"session_id": sid, "phase": "claim", "answer": "Both sides are equal."},
    )
    if case == "valid":
        assert response.json()["points"] == points[::-1]
    else:
        assert response.status_code == 502
    assert client.get(API + "sessions/" + sid).json()["phases"] == {}


def test_challenge_requires_attempt_and_seminar_requires_unlock(client, monkeypatch):
    path = API + "sessions/" + create(client)
    chat = AsyncMock(return_value="What happens at zero?")
    monkeypatch.setattr(client.app.state.gateway, "chat", chat)
    assert client.post(path + "/challenges").status_code == 422
    paper = dict(
        source="excerpt", assumptions="smooth", reconstruction="notes", failure_case="boundary"
    )
    assert client.post(API + "seminar/discussions", json=paper).status_code == 422
    chat.assert_not_called()
    phase = dict(phase="code", covered=[False], answer="print(0)")
    assert client.post(path + "/phases", json=phase).status_code == 200
    assert client.post(path + "/challenges").json() == {"message": "What happens at zero?"}
    assert json.loads(chat.await_args.args[1][1]["content"])["submission"] == "print(0)"
    assert client.get(path).json()["phases"] == {"code": 0}
