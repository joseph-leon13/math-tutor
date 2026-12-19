"""GET /health: liveness plus the router snapshot the compute pill renders."""

from fastapi import APIRouter

from notebook_tutor import __version__
from notebook_tutor.api.deps import PolicyDep
from notebook_tutor.schemas.backends import HealthResponse, RouterOut

router = APIRouter(tags=["health"])


@router.get("/health")
async def health(policy: PolicyDep) -> HealthResponse:
    """App status + active backend (id/label/latency) + every backend's status."""
    return HealthResponse(version=__version__, router=RouterOut.from_snapshot(policy.snapshot()))
