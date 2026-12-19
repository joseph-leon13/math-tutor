"""Async health poller: probes every pollable backend each interval and feeds the policy.

The probe itself (an HTTP call) is injected, so this package stays free of HTTP/model code.
"""

import asyncio
import contextlib
import logging
from collections.abc import Awaitable, Callable

from notebook_tutor.router.models import BackendSpec, ModelRole, ProbeResult
from notebook_tutor.router.policy import RouterPolicy

logger = logging.getLogger(__name__)
Probe = Callable[[BackendSpec, ModelRole], Awaitable[ProbeResult]]


class HealthPoller:
    """Runs `poll_once` every `interval_seconds` as a background task."""

    def __init__(self, policy: RouterPolicy, probe: Probe, interval_seconds: float = 5.0) -> None:
        self._policy = policy
        self._probe = probe
        self._interval = interval_seconds
        self._task: asyncio.Task[None] | None = None

    async def poll_once(self) -> None:
        """Probe every pollable (backend, role) endpoint at once; a raising probe is no answer."""
        targets = self._policy.pollable()
        outcomes = await asyncio.gather(
            *(self._probe(self._policy.spec(i), role) for i, role in targets),
            return_exceptions=True,
        )
        for (backend_id, role), outcome in zip(targets, outcomes, strict=True):
            if isinstance(outcome, BaseException):
                logger.warning("probe of %s/%s raised %r", backend_id, role.value, outcome)
                outcome = ProbeResult(ok=False, detail=f"probe failed ({type(outcome).__name__})")
            self._policy.record_probe(
                backend_id,
                role,
                ok=outcome.ok,
                latency_ms=outcome.latency_ms,
                detail=outcome.detail,
            )

    async def _run(self) -> None:
        while True:
            await self.poll_once()
            await asyncio.sleep(self._interval)

    def start(self) -> None:
        if self._task is None:
            self._task = asyncio.create_task(self._run(), name="router-health-poller")

    async def stop(self) -> None:
        if self._task is not None:
            self._task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await self._task
            self._task = None
