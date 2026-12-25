"""Gateway: per-role endpoint probing (model id must be served) and per-role chat routing."""

import asyncio
from types import SimpleNamespace

import httpx
import pytest
from openai import OpenAIError

from notebook_tutor.core.exceptions import NoBackendAvailableError, UpstreamModelError
from notebook_tutor.gateway import Gateway
from notebook_tutor.router import BackendSpec, Endpoint, ModelRole, RouterPolicy

TUTOR, OCR = ModelRole.TUTOR, ModelRole.OCR


def spec(api_key=None, ocr_url="http://spark:8001/v1") -> BackendSpec:
    return BackendSpec(
        "spark",
        "Spark",
        {
            TUTOR: Endpoint("http://spark:8000/v1", "qwen3.6-35b-a3b"),
            OCR: Endpoint(ocr_url, "paddleocr-vl-1.8"),
        },
        api_key=api_key,
    )


def gateway_with(handler, clock, specs=None):
    policy = RouterPolicy(specs or [spec()], clock=clock)
    transport = httpx.MockTransport(handler)
    return Gateway(policy, transport=transport), policy


def models_response(*ids: str) -> httpx.Response:
    return httpx.Response(200, json={"object": "list", "data": [{"id": i} for i in ids]})


def probe(gateway, backend_spec, role):
    return asyncio.run(gateway.probe(backend_spec, role))


def test_probe_is_up_only_when_the_expected_model_is_served(clock):
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return models_response("qwen3.6-35b-a3b" if ":8000" in str(request.url) else "other")

    gateway, _ = gateway_with(handler, clock)
    tutor = probe(gateway, spec(), TUTOR)
    assert tutor.ok and tutor.latency_ms is not None and tutor.detail is None
    ocr = probe(gateway, spec(), OCR)  # wrong model loaded: that role is down
    assert not ocr.ok
    assert "'paddleocr-vl-1.8' is not loaded" in ocr.detail and "other" in ocr.detail
    assert seen == ["http://spark:8000/v1/models", "http://spark:8001/v1/models"]


@pytest.mark.parametrize(
    ("response", "needle"),
    [
        (httpx.Response(500), "no answer"),
        (httpx.Response(200, text="<html>"), "did not return"),
        (httpx.Response(200, json={"data": "nope"}), "did not return"),
        (httpx.Response(200, json={}), "did not return"),
    ],
)
def test_probe_failures_carry_a_clear_detail(clock, response, needle):
    gateway, _ = gateway_with(lambda request: response, clock)
    result = probe(gateway, spec(), TUTOR)
    assert not result.ok and needle in result.detail


def test_probe_connection_error_and_unconfigured_endpoint(clock):
    def refuse(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    gateway, _ = gateway_with(refuse, clock)
    assert "no answer" in probe(gateway, spec(), TUTOR).detail
    assert probe(gateway, spec(ocr_url=None), OCR).detail == "no endpoint configured"


def test_the_machines_api_key_is_sent_to_both_endpoints(clock):
    headers = []

    def handler(request: httpx.Request) -> httpx.Response:
        headers.append(request.headers.get("authorization"))
        return models_response("qwen3.6-35b-a3b", "paddleocr-vl-1.8")

    gateway, _ = gateway_with(handler, clock, [spec(api_key="secret")])
    probe(gateway, spec(api_key="secret"), TUTOR)
    probe(gateway, spec(api_key="secret"), OCR)
    assert headers == ["Bearer secret", "Bearer secret"]


class FakeOpenAI:
    """Stands in for AsyncOpenAI: records the model, can be told to fail."""

    def __init__(self, calls, fail=False):
        async def create(model, messages, **options):
            calls.append(model)
            if fail:
                raise OpenAIError("down")
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=f"from {model}"))]
            )

        self.chat = SimpleNamespace(completions=SimpleNamespace(create=create))


def test_chat_uses_the_roles_own_endpoint_and_model(clock, monkeypatch):
    gateway, policy = gateway_with(lambda request: models_response(), clock)
    for role in (TUTOR, OCR):
        policy.record_probe("spark", role, ok=True, latency_ms=1.0)
    calls: list[str] = []
    built: list[tuple[str, ModelRole]] = []

    def client_for(backend_spec, role):
        built.append((backend_spec.id, role))
        return FakeOpenAI(calls)

    monkeypatch.setattr(gateway, "_client_for", client_for)
    assert asyncio.run(gateway.chat(TUTOR, [])) == "from qwen3.6-35b-a3b"
    assert asyncio.run(gateway.chat(OCR, [])) == "from paddleocr-vl-1.8"
    assert built == [("spark", TUTOR), ("spark", OCR)]


def test_only_the_tutor_gets_room_to_think(clock, monkeypatch):
    gateway, policy = gateway_with(lambda request: models_response(), clock)
    gateway._tutor_thinking = 1500
    limits = []

    async def create(model, messages, **options):
        limits.append(options.get("max_tokens"))
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="ok"))])

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    monkeypatch.setattr(gateway, "_client_for", lambda backend_spec, role: client)
    for role in (TUTOR, OCR):
        policy.record_probe("spark", role, ok=True, latency_ms=1.0)
        asyncio.run(gateway.chat(role, [], max_tokens=180))
    asyncio.run(gateway.chat(TUTOR, []))
    assert limits == [1680, 180, None]


def test_a_failed_chat_marks_only_that_role_down_and_nothing_serving_is_a_clear_error(
    clock, monkeypatch
):
    gateway, policy = gateway_with(lambda request: models_response(), clock)
    for role in (TUTOR, OCR):
        policy.record_probe("spark", role, ok=True, latency_ms=1.0)
    monkeypatch.setattr(gateway, "_client_for", lambda backend_spec, role: FakeOpenAI([], True))
    with pytest.raises(UpstreamModelError) as error:
        asyncio.run(gateway.chat(OCR, []))
    assert error.value.details == {"backend_id": "spark", "role": "ocr"}
    assert policy.active_id(OCR) is None and policy.active_id(TUTOR) == "spark"
    with pytest.raises(NoBackendAvailableError, match="ocr"):
        asyncio.run(gateway.chat(OCR, []))


def test_real_clients_are_built_per_role_with_that_roles_base_url(clock):
    gateway, _ = gateway_with(lambda request: models_response(), clock)
    tutor = gateway._client_for(spec(), TUTOR)
    ocr = gateway._client_for(spec(), OCR)
    assert str(tutor.base_url).rstrip("/") == "http://spark:8000/v1"
    assert str(ocr.base_url).rstrip("/") == "http://spark:8001/v1"
    assert tutor is gateway._client_for(spec(), TUTOR)
