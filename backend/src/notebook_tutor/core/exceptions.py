"""Typed service errors; api/errors.py maps them to {"error": {code, message, details}}."""

from typing import Any, ClassVar


class ServiceError(Exception):
    code: ClassVar[str] = "INTERNAL_ERROR"
    http_status: ClassVar[int] = 500

    def __init__(self, message: str, *, details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details: dict[str, Any] = details or {}


class NotFoundError(ServiceError):
    code, http_status = "NOT_FOUND", 404


class BackendNotFoundError(NotFoundError):
    code = "BACKEND_NOT_FOUND"


class InvalidRequestError(ServiceError):
    code, http_status = "INVALID_REQUEST", 422


class InvalidProblemRequestError(InvalidRequestError):
    code = "INVALID_PROBLEM"


class UpstreamModelError(ServiceError):
    code, http_status = "UPSTREAM_MODEL_ERROR", 502


class NoBackendAvailableError(ServiceError):
    code, http_status = "NO_BACKEND_AVAILABLE", 503
