"""Deterministic backend selection policy (ADR 0002, HANDOFF "Router rules"); injected clock.

- Backends are tried in user order; the first *eligible* one wins. Eligible = enabled, not
  `away_for_repair`, and online (a successful probe within `down_after_seconds`).
- Sticky per problem: once a problem is running on backend B, a higher-priority backend that
  recovers does NOT steal it; the switch back happens after `problem_completed()`. If B itself
  becomes ineligible, selection fails over immediately.
- `away_for_repair` / disabled backends are excluded and not polled (`pollable_ids`).
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from notebook_tutor.router.models import (
    BackendSpec,
    BackendStatus,
    BackendView,
    RouterSnapshot,
)


@dataclass
class _BackendState:
    spec: BackendSpec
    enabled: bool
    away_for_repair: bool = False
    since: float = 0.0  # reference point for "no answer yet" before the first good probe
    last_ok_at: float | None = None
    latency_ms: float | None = None


class RouterPolicy:
    """Mutable router state + the selection rules. Not thread-safe (single event loop)."""

    def __init__(
        self,
        specs: Sequence[BackendSpec],
        *,
        clock: Callable[[], float],
        down_after_seconds: float = 10.0,
    ) -> None:
        if len({spec.id for spec in specs}) != len(specs):
            raise ValueError("backend ids must be unique")
        self._clock = clock
        self._down_after = down_after_seconds
        now = clock()
        self._states = {
            spec.id: _BackendState(
                spec, enabled=spec.enabled and spec.base_url is not None, since=now
            )
            for spec in specs
        }
        self._order = [spec.id for spec in specs]
        self._problem_active = False
        self._current: str | None = None

    # -- observation ---------------------------------------------------------------------

    def status(self, backend_id: str) -> BackendStatus:
        state = self._states[backend_id]
        if state.away_for_repair:
            return BackendStatus.AWAY
        if state.spec.base_url is None:
            return BackendStatus.UNKNOWN  # not configured: never probed, never "offline"
        now = self._clock()
        if state.last_ok_at is not None:
            fresh = now - state.last_ok_at <= self._down_after
            return BackendStatus.ONLINE if fresh else BackendStatus.OFFLINE
        return (
            BackendStatus.OFFLINE if now - state.since > self._down_after else BackendStatus.UNKNOWN
        )

    def pollable_ids(self) -> list[str]:
        """Backends worth probing: enabled and not away (away stops retries)."""
        return [
            i
            for i in self._order
            if self._states[i].enabled and not self._states[i].away_for_repair
        ]

    def spec(self, backend_id: str) -> BackendSpec:
        return self._states[backend_id].spec

    def order(self) -> list[str]:
        return list(self._order)

    # -- health input --------------------------------------------------------------------

    def record_probe(self, backend_id: str, *, ok: bool, latency_ms: float | None = None) -> None:
        """Feed one probe result. A failure alone does not mark a backend down; silence does."""
        state = self._states[backend_id]
        if ok:
            state.last_ok_at = self._clock()
            state.latency_ms = latency_ms
        self._reevaluate()

    def report_request_failure(self, backend_id: str) -> None:
        """A real request failed: stop trusting the backend until the next successful probe."""
        state = self._states[backend_id]
        state.last_ok_at = None
        state.since = self._clock() - self._down_after - 1
        self._reevaluate()

    # -- selection -----------------------------------------------------------------------

    def begin_problem(self) -> None:
        """A new problem starts: forget any stickiness and pick the best backend again."""
        self._problem_active = True
        self._current = None
        self._reevaluate()

    def problem_completed(self) -> None:
        """The problem is done: the next selection returns to the highest-priority backend."""
        self._problem_active = False
        self._current = None
        self._reevaluate()

    def active_id(self) -> str | None:
        """Backend that should serve the next request (None = nothing usable)."""
        self._reevaluate()
        return self._current

    def _eligible(self, backend_id: str) -> bool:
        state = self._states[backend_id]
        return (
            state.enabled
            and not state.away_for_repair
            and self.status(backend_id) is BackendStatus.ONLINE
        )

    def _reevaluate(self) -> None:
        if self._problem_active and self._current and self._eligible(self._current):
            return  # sticky: keep serving this problem from where it started
        preferred = next((i for i in self._order if self._eligible(i)), None)
        self._current = preferred

    # -- user controls -------------------------------------------------------------------

    def set_enabled(self, backend_id: str, enabled: bool) -> None:
        state = self._states[backend_id]
        if enabled and state.spec.base_url is None:
            raise ValueError(f"backend {backend_id!r} has no base_url configured")
        if enabled and not state.enabled:
            self._forget_health(state)
        state.enabled = enabled
        self._reevaluate()

    def set_away_for_repair(self, backend_id: str, away: bool) -> None:
        state = self._states[backend_id]
        if state.away_for_repair and not away:
            self._forget_health(state)  # stale pre-repair health must not count
        state.away_for_repair = away
        self._reevaluate()

    def move(self, backend_id: str, position: int) -> None:
        """Move a backend to zero-based `position` in the priority order."""
        if not 0 <= position < len(self._order):
            raise ValueError(f"position must be between 0 and {len(self._order) - 1}")
        self._order.remove(backend_id)
        self._order.insert(position, backend_id)
        self._reevaluate()

    def _forget_health(self, state: _BackendState) -> None:
        state.last_ok_at = None
        state.latency_ms = None
        state.since = self._clock()

    # -- snapshot ------------------------------------------------------------------------

    def snapshot(self) -> RouterSnapshot:
        views = tuple(
            BackendView(
                id=i,
                label=self._states[i].spec.label,
                base_url=self._states[i].spec.base_url,
                models=dict(self._states[i].spec.models),
                enabled=self._states[i].enabled,
                away_for_repair=self._states[i].away_for_repair,
                status=self.status(i),
                latency_ms=self._states[i].latency_ms,
            )
            for i in self._order
        )
        return RouterSnapshot(active_id=self.active_id(), backends=views)
