"""The one model seam (ADR 0002): the only module allowed to import `openai`.

Callers ask for a role; the router picks the backend for that role; this client talks
OpenAI-compatible HTTP to that role's endpoint (one process per model: vLLM on the Spark,
llama.cpp on the desktop). `recognize_formula()` reads one PNG. `probe()` feeds the
router's health poller.
"""

import asyncio
import math
import time
from collections.abc import Sequence
from typing import Any

import httpx
from openai import AsyncOpenAI, OpenAIError
from openai.types.chat import ChatCompletion

from notebook_tutor.core.exceptions import NoBackendAvailableError, UpstreamModelError
from notebook_tutor.router import BackendSpec, ModelRole, ProbeResult, RouterPolicy

PLACEHOLDER_API_KEY = "not-needed"  # local servers ignore it; the SDK refuses an empty one


class Gateway:
    """Role-based chat + health probing over the router's active backend."""

    def __init__(
        self,
        policy: RouterPolicy,
        *,
        probe_timeout_seconds: float = 3.0,
        model_timeout_seconds: float = 60.0,
        tutor_thinking_tokens: int = 0,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._policy = policy
        self._model_timeout = model_timeout_seconds
        self._tutor_thinking = tutor_thinking_tokens
        self._http = httpx.AsyncClient(timeout=probe_timeout_seconds, transport=transport)
        self._clients: dict[tuple[str, ModelRole], AsyncOpenAI] = {}

    async def probe(self, spec: BackendSpec, role: ModelRole) -> ProbeResult:
        """`GET {base_url}/models` on the role's endpoint. It is up only if it answers 2xx AND the
        expected model id is in `data[].id`; a wrong model loaded means that role is down."""
        endpoint = spec.endpoints[role]
        if endpoint.base_url is None:
            return ProbeResult(ok=False, detail="no endpoint configured")
        started = time.perf_counter()
        try:
            response = await self._http.get(
                f"{endpoint.base_url.rstrip('/')}/models", headers=self._auth_headers(spec)
            )
            response.raise_for_status()
            served = [item["id"] for item in response.json()["data"]]
        except httpx.HTTPError as error:
            return ProbeResult(ok=False, detail=f"no answer from {endpoint.base_url} ({error!r})")
        except (ValueError, KeyError, TypeError):
            return ProbeResult(ok=False, detail="GET /models did not return {data: [{id}]}")
        latency_ms = (time.perf_counter() - started) * 1000
        if endpoint.model not in served:
            found = ", ".join(map(str, served[:5])) or "nothing"
            detail = f"model {endpoint.model!r} is not loaded (serving: {found})"
            return ProbeResult(ok=False, latency_ms=latency_ms, detail=detail)
        return ProbeResult(ok=True, latency_ms=latency_ms)

    async def chat(
        self, role: ModelRole, messages: Sequence[dict[str, Any]], **options: Any
    ) -> str:
        """One chat completion on the role's active backend; a failure marks that role down."""
        if role is ModelRole.TUTOR:
            extra = dict(options.get("extra_body") or {})
            extra["chat_template_kwargs"] = {
                **extra.get("chat_template_kwargs", {}),
                "enable_thinking": False,
            }
            options["extra_body"] = extra
        _, completion = await self._completion(role, messages, **options)
        return completion.choices[0].message.content or ""

    async def recognize_formula(self, image_base64: str) -> tuple[str, str, float | None]:
        """Retry once on a different healthy OCR host, including a mid-request outage."""
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {"url": "data:image/png;base64," + image_base64},
                    },
                    {"type": "text", "text": "Formula Recognition:"},
                ],
            }
        ]
        for attempt in range(2):
            try:
                host, reply = await self._completion(
                    ModelRole.OCR,
                    messages,
                    temperature=0,
                    max_tokens=512,
                    logprobs=True,
                    top_logprobs=1,
                )
                break
            except UpstreamModelError as error:
                active = self._policy.active_id(ModelRole.OCR)
                if attempt or active is None or active == error.details["backend_id"]:
                    raise
        if not isinstance(reply, ChatCompletion) or not reply.choices:
            raise UpstreamModelError("Missing OCR choice")
        choice = reply.choices[0]
        raw = choice.message.content if choice.message else None
        if not isinstance(raw, str) or not raw.strip() or choice.finish_reason != "stop":
            raise UpstreamModelError("Empty or incomplete OCR reading")
        # Geometric mean token probability, not a calibrated probability of correctness.
        scores = [t.logprob for t in (choice.logprobs.content or [])] if choice.logprobs else []
        confidence = None
        if scores and all(
            isinstance(v, (int, float)) and math.isfinite(v) and v <= 0 for v in scores
        ):
            confidence = math.exp(sum(scores) / len(scores))
        return host, raw, confidence

    async def alternate_formula(self, image_base64: str) -> tuple[str, str]:
        """A second transcription only. Never send the problem, verdict or first guess."""
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {"url": "data:image/png;base64," + image_base64},
                    },
                    {
                        "type": "text",
                        "text": (
                            "Transcribe this handwritten mathematical expression exactly "
                            "into LaTeX. Preserve primes, radicals, fraction bars and "
                            "grouping. No display delimiters. Return only the formula. "
                            "Do not solve or add notation."
                        ),
                    },
                ],
            }
        ]
        host, reply = await self._completion(
            ModelRole.TUTOR,
            messages,
            alternative=True,
            temperature=0,
            max_tokens=512,
            extra_body={"chat_template_kwargs": {"enable_thinking": False}},
        )
        choice = reply.choices[0] if isinstance(reply, ChatCompletion) and reply.choices else None
        raw = choice.message.content if choice and choice.message else None
        if (
            not choice
            or choice.finish_reason != "stop"
            or not raw
            or not raw.strip()
            or len(raw) > 1024
            or "<think>" in raw
        ):
            raise UpstreamModelError("No usable alternate reading")
        return host, raw

    async def _completion(
        self,
        role: ModelRole,
        messages: Sequence[dict[str, Any]],
        *,
        alternative: bool = False,
        **options: Any,
    ) -> tuple[str, ChatCompletion]:
        backend_id = (
            self._policy.alternative_id(role) if alternative else self._policy.active_id(role)
        )
        if backend_id is None:
            raise NoBackendAvailableError(f"no backend is serving the {role.value!r} role")
        spec = self._policy.spec(backend_id)
        endpoint = spec.endpoints[role]
        # Thinking counts towards max_tokens, and some tutor models can't switch it off.
        if role is ModelRole.TUTOR and "max_tokens" in options:
            options["max_tokens"] += self._tutor_thinking
        try:
            async with asyncio.timeout(
                min(10.0, self._model_timeout) if role is ModelRole.OCR else None
            ):
                completion = await self._client_for(spec, role).chat.completions.create(
                    model=endpoint.model, messages=list(messages), **options
                )
        except (OpenAIError, TimeoutError) as error:
            self._policy.report_request_failure(backend_id, role)
            raise UpstreamModelError(
                f"backend {backend_id!r} failed on role {role.value!r}: {type(error).__name__}",
                details={"backend_id": backend_id, "role": role.value},
            ) from error
        return backend_id, completion

    async def aclose(self) -> None:
        await self._http.aclose()
        for client in self._clients.values():
            await client.close()

    def _client_for(self, spec: BackendSpec, role: ModelRole) -> AsyncOpenAI:
        key = (spec.id, role)
        if key not in self._clients:
            self._clients[key] = AsyncOpenAI(
                base_url=spec.endpoints[role].base_url,
                api_key=spec.api_key or PLACEHOLDER_API_KEY,
                timeout=self._model_timeout,
                max_retries=0,  # failover is the router's job, not the SDK's
            )
        return self._clients[key]

    @staticmethod
    def _auth_headers(spec: BackendSpec) -> dict[str, str]:
        return {"Authorization": f"Bearer {spec.api_key}"} if spec.api_key else {}
