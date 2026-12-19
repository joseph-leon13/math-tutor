"""Backend list and user controls (enable, away for repair, priority order)."""

import asyncio

from fastapi import APIRouter, Request

from notebook_tutor.api.deps import PolicyDep, SettingsDep
from notebook_tutor.core.exceptions import BackendNotFoundError, InvalidRequestError
from notebook_tutor.db.compute import Preference, save_preferences
from notebook_tutor.router import RouterPolicy
from notebook_tutor.schemas.backends import BackendOut, BackendPatch, BackendsResponse

router = APIRouter(prefix="/backends", tags=["backends"])


def _response(policy: RouterPolicy) -> BackendsResponse:
    snapshot = policy.snapshot()
    return BackendsResponse(
        active_id=snapshot.active_id,
        active_roles={role.value: pick for role, pick in snapshot.active_by_role.items()},
        backends=[BackendOut.from_view(view) for view in snapshot.backends],
    )


@router.get("")
async def list_backends(policy: PolicyDep) -> BackendsResponse:
    """Backends in priority order with live status."""
    return _response(policy)


def _apply(policy: RouterPolicy, backend_id: str, patch: BackendPatch) -> None:
    if patch.enabled is not None:
        policy.set_enabled(backend_id, patch.enabled)
    if patch.away_for_repair is not None:
        policy.set_away_for_repair(backend_id, patch.away_for_repair)
    if patch.order is not None:
        policy.move(backend_id, patch.order)


def _proposed(policy: RouterPolicy, backend_id: str, patch: BackendPatch) -> list[Preference]:
    # Stage changes on a separate policy so validation uses the same rules
    # without touching live health or the current problem's sticky choices.
    candidate = RouterPolicy([policy.spec(k) for k in policy.order()], clock=lambda: 0.0)
    for machine in policy.snapshot().backends:
        candidate.set_enabled(machine.id, machine.enabled)
        candidate.set_away_for_repair(machine.id, machine.away_for_repair)
    try:
        _apply(candidate, backend_id, patch)
    except ValueError as error:
        raise InvalidRequestError(str(error), details={"backend_id": backend_id}) from error
    return [Preference(b.id, b.enabled, b.away_for_repair) for b in candidate.snapshot().backends]


@router.patch("/{backend_id}")
async def patch_backend(
    backend_id: str, patch: BackendPatch, policy: PolicyDep, settings: SettingsDep, request: Request
) -> BackendsResponse:
    """Publish only a validated, committed change. Serialize edits per app instance."""
    if backend_id not in policy.order():
        raise BackendNotFoundError(
            f"unknown backend: {backend_id!r}", details={"backend_id": backend_id}
        )
    state = request.app.state
    if not hasattr(state, "compute_lock"):
        state.compute_lock = asyncio.Lock()
    async with state.compute_lock:
        proposed = _proposed(policy, backend_id, patch)
        write = asyncio.create_task(
            asyncio.to_thread(save_preferences, settings.database_path, proposed)
        )
        try:
            await asyncio.shield(write)
        except asyncio.CancelledError:
            # SQLite may still commit after a disconnect. Keep memory consistent
            # before letting a subsequent PATCH use it as a starting point.
            await write
            _apply(policy, backend_id, patch)
            raise
        _apply(policy, backend_id, patch)
        return _response(policy)
