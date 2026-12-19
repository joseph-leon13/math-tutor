"""Deterministic backend selection policy (ADR 0002, HANDOFF "Router rules"); injected clock.

Selection is PER ROLE (tutor, ocr): each is its own process, so each fails over on its own. For one
role:
- Backends are tried in user order; the first *eligible* one wins. Eligible = enabled, not
  `away_for_repair`, and online (a successful probe of THAT role's endpoint within
  `down_after_seconds`).
- Sticky per problem: once a problem is running on backend B for a role, a higher-priority backend
  that recovers does NOT steal it; the switch back happens after `problem_completed()`. If B
  itself becomes ineligible for that role, selection fails over immediately.
- `away_for_repair` / disabled backends are excluded and not polled (`pollable`).
A backend's own status is its tutor role's.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

from notebook_tutor.router.models import (
    BackendSpec,
    BackendStatus,
    BackendView,
    ModelRole,
    RoleView,
    RouterSnapshot,
)


@dataclass
class _RoleState:
    since: float = 0.0  # reference point for "no answer yet" before the first good probe
    last_ok_at: float | None = None
    latency_ms: float | None = None
    detail: str | None = None  # why the last probe failed


@dataclass
class _BackendState:
    spec: BackendSpec
    enabled: bool
    away_for_repair: bool = False
    roles: dict[ModelRole, _RoleState] = field(default_factory=dict)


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
                spec,
                enabled=spec.enabled and spec.has_endpoint,
                roles={role: _RoleState(since=now) for role in ModelRole},
            )
            for spec in specs
        }
        self._order = [spec.id for spec in specs]
        self._problem_active = False
        self._current: dict[ModelRole, str | None] = {role: None for role in ModelRole}

    # -- observation ---------------------------------------------------------------------

    def role_status(self, backend_id: str, role: ModelRole) -> BackendStatus:
        state = self._states[backend_id]
        if state.away_for_repair:
            return BackendStatus.AWAY
        if not state.spec.endpoints[role].configured:
            return BackendStatus.UNKNOWN  # not configured: never probed, never "offline"
        role_state = state.roles[role]
        now = self._clock()
        if role_state.last_ok_at is not None:
            fresh = now - role_state.last_ok_at <= self._down_after
            return BackendStatus.ONLINE if fresh else BackendStatus.OFFLINE
        waited = now - role_state.since > self._down_after
        return BackendStatus.OFFLINE if waited else BackendStatus.UNKNOWN

    def status(self, backend_id: str) -> BackendStatus:
        """A backend is online iff its tutor role is."""
        return self.role_status(backend_id, ModelRole.TUTOR)

    def pollable(self) -> list[tuple[str, ModelRole]]:
        """(backend, role) endpoints worth probing: configured, enabled, not away."""
        return [
            (backend_id, role)
            for backend_id in self._order
            if self._states[backend_id].enabled and not self._states[backend_id].away_for_repair
            for role in ModelRole
            if self._states[backend_id].spec.endpoints[role].configured
        ]

    def spec(self, backend_id: str) -> BackendSpec:
        return self._states[backend_id].spec

    def order(self) -> list[str]:
        return list(self._order)

    # -- health input --------------------------------------------------------------------

    def record_probe(
        self,
        backend_id: str,
        role: ModelRole,
        *,
        ok: bool,
        latency_ms: float | None = None,
        detail: str | None = None,
    ) -> None:
        """Feed one probe result. A failure alone does not mark a role down; silence does."""
        role_state = self._states[backend_id].roles[role]
        if ok:
            role_state.last_ok_at = self._clock()
            role_state.latency_ms = latency_ms
            role_state.detail = None
        else:
            role_state.detail = detail
        self._reevaluate()

    def report_request_failure(self, backend_id: str, role: ModelRole) -> None:
        """A real request failed: stop trusting this role until the next successful probe."""
        role_state = self._states[backend_id].roles[role]
        role_state.last_ok_at = None
        role_state.since = self._clock() - self._down_after - 1
        self._reevaluate()

    # -- selection -----------------------------------------------------------------------

    def begin_problem(self) -> None:
        """A new problem starts: forget any stickiness and pick the best backends again."""
        self._problem_active = True
        self._current = {role: None for role in ModelRole}
        self._reevaluate()

    def problem_completed(self) -> None:
        """The problem is done: the next selection returns to the highest-priority backends."""
        self._problem_active = False
        self._current = {role: None for role in ModelRole}
        self._reevaluate()

    def active_id(self, role: ModelRole = ModelRole.TUTOR) -> str | None:
        """Backend that should serve the next request for `role` (None = nothing usable)."""
        self._reevaluate()
        return self._current[role]

    def alternative_id(self, role: ModelRole) -> str | None:
        """Prefer an independent reader without changing the active problem's route."""
        active = self.active_id(role)
        return next(
            (host for host in self._order if host != active and self._eligible(host, role)), active
        )

    def _eligible(self, backend_id: str, role: ModelRole) -> bool:
        state = self._states[backend_id]
        return (
            state.enabled
            and not state.away_for_repair
            and self.role_status(backend_id, role) is BackendStatus.ONLINE
        )

    def _reevaluate(self) -> None:
        for role in ModelRole:
            current = self._current[role]
            if self._problem_active and current and self._eligible(current, role):
                continue  # sticky: keep serving this problem from where it started
            self._current[role] = next((i for i in self._order if self._eligible(i, role)), None)

    # -- user controls -------------------------------------------------------------------

    def set_enabled(self, backend_id: str, enabled: bool) -> None:
        state = self._states[backend_id]
        if enabled and not state.spec.has_endpoint:
            raise ValueError(f"backend {backend_id!r} has no endpoint configured")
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
        for role_state in state.roles.values():
            role_state.last_ok_at = None
            role_state.latency_ms = None
            role_state.detail = None
            role_state.since = self._clock()

    # -- snapshot ------------------------------------------------------------------------

    def snapshot(self) -> RouterSnapshot:
        self._reevaluate()
        views = []
        for backend_id in self._order:
            state = self._states[backend_id]
            roles = {
                role: RoleView(
                    self.role_status(backend_id, role),
                    state.roles[role].latency_ms,
                    state.roles[role].detail,
                )
                for role in ModelRole
            }
            views.append(
                BackendView(
                    id=backend_id,
                    label=state.spec.label,
                    endpoints=dict(state.spec.endpoints),
                    enabled=state.enabled,
                    away_for_repair=state.away_for_repair,
                    status=roles[ModelRole.TUTOR].status,
                    latency_ms=roles[ModelRole.TUTOR].latency_ms,
                    roles=roles,
                )
            )
        return RouterSnapshot(
            active_id=self._current[ModelRole.TUTOR],
            active_by_role=dict(self._current),
            backends=tuple(views),
        )
