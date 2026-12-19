"""Exercise /ink through the real SDK with an in-memory HTTP transport."""

import base64
import json
import math
import struct
import zlib

import httpx2 as httpx
import pytest

from notebook_tutor.router import ModelRole


def crop(width=1):
    def chunk(tag, body):
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body))

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, 1, 8, 0, 0, 0, 0))
    return base64.b64encode(
        png + chunk(b"IDAT", zlib.compress(b"\0" + bytes(width))) + chunk(b"IEND", b"")
    ).decode()


BODY = {"image_base64": crop(), "problem": {"kind": "differentiate", "expression": "x^2"}}


@pytest.mark.parametrize(
    "encoded", ["", "!", "YWJj", crop(2049), crop()[:-4], "a" * (4 * 1024 * 1024 + 1)]
)
def test_bad_crop(client, encoded):
    response = client.post("/api/v1/ink", json={**BODY, "image_base64": encoded})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert len(response.content) < 1024


def test_offline(client):
    response = client.post("/api/v1/ink", json=BODY)
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "NO_BACKEND_AVAILABLE"


def serve(client, handler):
    policy = client.app.state.policy
    for host, role in policy.pollable():
        policy.record_probe(host, role, ok=True)
    gateway = client.app.state.gateway
    for host in policy.order():
        sdk = gateway._client_for(policy.spec(host), ModelRole.OCR)
        sdk._client._transport = httpx.MockTransport(handler)
    return policy


def completion(raw, finish="stop", scores=None):
    return httpx.Response(
        200,
        json={
            "id": "reading",
            "object": "chat.completion",
            "created": 0,
            "model": "ocr",
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": raw},
                    "finish_reason": finish,
                    "logprobs": {
                        "content": [
                            {"token": "x", "logprob": v, "top_logprobs": []} for v in scores
                        ]
                    }
                    if scores
                    else None,
                }
            ],
        },
    )


def test_same_request_falls_back_on_ocr_only(client):
    calls = []

    def respond(request):
        calls.append(request.url.host)
        payload = json.loads(request.content)
        assert payload["temperature"] == 0 and payload["logprobs"]
        image, prompt = payload["messages"][0]["content"]
        assert image["image_url"]["url"] == "data:image/png;base64," + BODY["image_base64"]
        assert prompt["text"] == "Formula Recognition:"
        if request.url.host == "spark.invalid":
            raise httpx.ConnectError("down")
        return completion(r"\[{f(x)=2x}\]", scores=[-0.1, -0.3])

    policy = serve(client, respond)
    response = client.post("/api/v1/ink", json=BODY)
    assert calls == ["spark.invalid", "desktop.invalid"]
    assert policy.active_id(ModelRole.TUTOR) == "spark"
    assert response.json() == {
        "backend_id": "desktop",
        "normalized_latex": "f(x)=2x",
        "raw_latex": r"\[{f(x)=2x}\]",
        "confidence": pytest.approx(math.exp(-0.2)),
        "flags": ["prime_risk"],
        "needs_confirmation": True,
    }


@pytest.mark.parametrize("raw,finish", [("", "stop"), ("x", "length")])
def test_incomplete(client, raw, finish):
    serve(client, lambda _: completion(raw, finish))
    response = client.post("/api/v1/ink", json=BODY)
    assert response.status_code == 502
    assert response.json()["error"]["code"] == "UPSTREAM_MODEL_ERROR"


def test_missing_scores(client):
    serve(client, lambda _: completion("f'(x)=2x"))
    reading = client.post("/api/v1/ink", json=BODY).json()
    assert reading["normalized_latex"] == "f'(x)=2x"
    assert not reading["needs_confirmation"] and reading["confidence"] is None


def test_both_hosts_down(client):
    policy = serve(client, lambda _: httpx.Response(503))
    response = client.post("/api/v1/ink", json=BODY)
    assert response.status_code == 502
    assert policy.active_id(ModelRole.OCR) is None
    assert policy.active_id(ModelRole.TUTOR) == "spark"


def test_second_reading_is_independent_and_respects_away(client):
    hosts = []

    def respond(request):
        payload = json.loads(request.content)
        assert payload["chat_template_kwargs"]["enable_thinking"] is False
        assert "x^2" not in json.dumps(payload["messages"])
        hosts.append(request.url.host)
        return completion(r"\sqrt{x+1}")

    policy = serve(client, respond)
    for host in policy.order():
        client.app.state.gateway._client_for(
            policy.spec(host), ModelRole.TUTOR
        )._client._transport = httpx.MockTransport(respond)
    for host in ("desktop", "spark"):
        response = client.post("/api/v1/ink/alternatives", json=BODY)
        assert response.json()["backend_id"] == host
        assert response.json()["flags"] == ["grouping_risk"]
        assert policy.active_id(ModelRole.TUTOR) == "spark"
        policy.set_away_for_repair("desktop", True)
    assert hosts == ["desktop.invalid", "spark.invalid"]
