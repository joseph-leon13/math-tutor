"""Backend list and user controls (enable, away for repair, priority order)."""

from fastapi import APIRouter

from notebook_tutor.api.deps import PolicyDep
from notebook_tutor.core.exceptions import BackendNotFoundError, InvalidRequestError
from notebook_tutor.router import RouterPolicy
from notebook_tutor.schemas.backends import BackendOut, BackendPatch, BackendsResponse

router = APIRouter(prefix="/backends", tags=["backends"])


def _response(policy: RouterPolicy) -> BackendsResponse:
    snapshot = policy.snapshot()
    return BackendsResponse(
        active_id=snapshot.active_id,
        backends=[BackendOut.from_view(view) for view in snapshot.backends],
    )


@router.get("")
async def list_backends(policy: PolicyDep) -> BackendsResponse:
    """Backends in priority order with live status."""
    return _response(policy)


@router.patch("/{backend_id}")
async def patch_backend(
    backend_id: str, patch: BackendPatch, policy: PolicyDep
) -> BackendsResponse:
    """Apply any of enabled / away_for_repair / order and return the whole updated list."""
    if backend_id not in policy.order():
        raise BackendNotFoundError(
            f"unknown backend: {backend_id!r}", details={"backend_id": backend_id}
        )
    try:
        if patch.enabled is not None:
            policy.set_enabled(backend_id, patch.enabled)
        if patch.away_for_repair is not None:
            policy.set_away_for_repair(backend_id, patch.away_for_repair)
        if patch.order is not None:
            policy.move(backend_id, patch.order)
    except ValueError as error:
        raise InvalidRequestError(str(error), details={"backend_id": backend_id}) from error
    return _response(policy)
