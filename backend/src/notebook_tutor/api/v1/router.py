"""The /api/v1 router (single-user app on a private network: no auth layer)."""

from fastapi import APIRouter

from notebook_tutor.api.v1 import backends, check, health

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(backends.router)
api_router.include_router(check.router)
