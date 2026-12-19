"""The one model seam (ADR 0002): the only module allowed to import `openai`.

Callers ask for a role; the router picks the backend; this client talks OpenAI-compatible HTTP to
it (vLLM on the Spark, llama.cpp on the desktop). Phase 3/4 build on `chat()`; `probe()` feeds the
router's health poller.
"""

import time
from collections.abc import Sequence
from typing import Any

import httpx
from openai import AsyncOpenAI, OpenAIError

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
    ) -> None:
        self._policy = policy
        self._model_timeout = model_timeout_seconds
        self._http = httpx.AsyncClient(timeout=probe_timeout_seconds)
        self._clients: dict[str, AsyncOpenAI] = {}

    async def probe(self, spec: BackendSpec) -> ProbeResult:
        """`GET {base_url}/models`; any 2xx within the timeout is "answered"."""
        if spec.base_url is None:
            return ProbeResult(ok=False)
        started = time.perf_counter()
        try:
            response = await self._http.get(
                f"{spec.base_url.rstrip('/')}/models", headers=self._auth_headers(spec)
            )
            response.raise_for_status()
        except httpx.HTTPError:
            return ProbeResult(ok=False)
        return ProbeResult(ok=True, latency_ms=(time.perf_counter() - started) * 1000)

    async def chat(
        self, role: ModelRole, messages: Sequence[dict[str, Any]], **options: Any
    ) -> str:
        """One chat completion on the active backend; a failure marks it down for failover."""
        backend_id = self._policy.active_id()
        if backend_id is None:
            raise NoBackendAvailableError("no model backend is online")
        spec = self._policy.spec(backend_id)
        try:
            completion = await self._client_for(spec).chat.completions.create(
                model=spec.models[role.value], messages=list(messages), **options
            )
        except (OpenAIError, KeyError) as error:
            self._policy.report_request_failure(backend_id)
            raise UpstreamModelError(
                f"backend {backend_id!r} failed on role {role.value!r}: {type(error).__name__}",
                details={"backend_id": backend_id, "role": role.value},
            ) from error
        return completion.choices[0].message.content or ""

    async def aclose(self) -> None:
        await self._http.aclose()
        for client in self._clients.values():
            await client.close()

    def _client_for(self, spec: BackendSpec) -> AsyncOpenAI:
        if spec.id not in self._clients:
            self._clients[spec.id] = AsyncOpenAI(
                base_url=spec.base_url,
                api_key=spec.api_key or PLACEHOLDER_API_KEY,
                timeout=self._model_timeout,
                max_retries=0,  # failover is the router's job, not the SDK's
            )
        return self._clients[spec.id]

    @staticmethod
    def _auth_headers(spec: BackendSpec) -> dict[str, str]:
        return {"Authorization": f"Bearer {spec.api_key}"} if spec.api_key else {}
