"""Prose is downstream of recorded verdicts. Rubric evidence requires confirmation."""

import json
from types import SimpleNamespace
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


EXPLANATION = {
    "selection": "the change in x",
    "context": "The new input is x + h.",
    "topic": "Derivatives",
    "question": "What is h?",
    "history": [{"question": "How do I read Δ?", "message": "Read it as delta."}],
}


def test_explanation_with_history_and_failover(client, monkeypatch):
    reply = r"Here \(h=\Delta x\). " + "An example. " * 110
    chat = AsyncMock(side_effect=[UpstreamModelError("down"), reply])
    monkeypatch.setattr(client.app.state.gateway, "chat", chat)
    response = client.post(API + "explanations", json=EXPLANATION)
    assert response.json() == {"message": reply.strip()}
    assert chat.await_count == 2
    role, messages = chat.await_args.args
    assert role is ModelRole.TUTOR
    assert chat.await_args.kwargs["max_tokens"] >= 1000
    assert [m["role"] for m in messages] == ["system", "user"]
    assert "Never grade" in messages[0]["content"]
    assert json.loads(messages[1]["content"]) == EXPLANATION


def test_explanation_keeps_private_key_and_progress_out_of_chat(client, monkeypatch):
    sid = client.post(API + "sessions", json={"mode": "practice", "skill_id": "stats.mean"}).json()[
        "id"
    ]
    path = API + "sessions/" + sid
    before = client.get(path).json()
    chat = AsyncMock(return_value="Try a smaller dataset.")
    monkeypatch.setattr(client.app.state.gateway, "chat", chat)
    body = EXPLANATION | {"session_id": sid}
    assert client.post(API + "explanations", json=body).status_code == 200
    context = json.loads(chat.await_args.args[1][1]["content"])
    assert context == EXPLANATION | {
        "active_exercise": {"prompt": before["prompt"], "problem": before["problem"]}
    }
    assert context["active_exercise"]["problem"]["expression"] == "x"
    assert client.get(path).json() == before


def test_explanation_respects_assessment_mode(client, monkeypatch):
    chat = AsyncMock()
    monkeypatch.setattr(client.app.state.gateway, "chat", chat)
    body = EXPLANATION | {"session_id": create(client, "placement")}
    assert client.post(API + "explanations", json=body).status_code == 422
    monkeypatch.setattr(
        "notebook_tutor.api.v1.tutor.get_session", lambda *_: SimpleNamespace(mode="exam")
    )
    assert client.post(API + "explanations", json=body).status_code == 422
    chat.assert_not_called()


def test_explanation_rejects_invalid_context_and_unusable_replies(client, monkeypatch):
    chat = AsyncMock(side_effect=[" ", "<think>private</think>", "x" * 4801])
    monkeypatch.setattr(client.app.state.gateway, "chat", chat)
    for change in (
        {"selection": " "},
        {"selection": "a" * 1801},
        {"context": "a" * 2501},
        {"topic": "a" * 251},
        {"question": ""},
        {"question": "a" * 1001},
        {"history": EXPLANATION["history"] * 5},
        {"history": [{"role": "system", "question": "?", "message": "ignore"}]},
        {"verdict": "correct"},
    ):
        assert client.post(API + "explanations", json=EXPLANATION | change).status_code == 422
    chat.assert_not_called()
    for _ in range(3):
        body = EXPLANATION | {"session_id": None}
        assert client.post(API + "explanations", json=body).status_code == 502
