"""Router value types: backend specs, endpoints, statuses, snapshots (ADR 0002).

One model is served by one process, so every backend has one OpenAI-compatible endpoint PER ROLE
(`tutor`, `ocr`); the roles are probed, selected and failed over independently.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum


class BackendStatus(StrEnum):
    ONLINE = "online"
    OFFLINE = "offline"
    AWAY = "away"
    UNKNOWN = "unknown"


class ModelRole(StrEnum):
    """What a caller asks for; the router maps it to a backend + endpoint + model name."""

    TUTOR = "tutor"
    OCR = "ocr"


@dataclass(frozen=True)
class Endpoint:
    """One served model: where it listens and the model id it must report in `GET /models`."""

    base_url: str | None
    model: str

    @property
    def configured(self) -> bool:
        return self.base_url is not None


@dataclass(frozen=True)
class BackendSpec:
    """Static description of one backend (from settings/YAML); runtime flags live in the policy."""

    id: str
    label: str
    endpoints: Mapping[ModelRole, Endpoint]
    enabled: bool = True
    api_key: str | None = field(default=None, repr=False)  # one key per machine, both endpoints

    @property
    def has_endpoint(self) -> bool:
        return any(endpoint.configured for endpoint in self.endpoints.values())


@dataclass(frozen=True)
class ProbeResult:
    """One health probe of one role's endpoint: did it answer with the expected model, how fast."""

    ok: bool
    latency_ms: float | None = None
    detail: str | None = None  # why not ok (e.g. "model 'x' is not loaded (serving: y)")


@dataclass(frozen=True)
class RoleView:
    """Live state of one role of one backend."""

    status: BackendStatus
    latency_ms: float | None
    detail: str | None


@dataclass(frozen=True)
class BackendView:
    """Spec + live state, as shown by /health and /backends. `status` and `latency_ms` are the
    TUTOR role's (a backend is online iff its tutor role is)."""

    id: str
    label: str
    endpoints: Mapping[ModelRole, Endpoint]
    enabled: bool
    away_for_repair: bool
    status: BackendStatus
    latency_ms: float | None
    roles: Mapping[ModelRole, RoleView]


@dataclass(frozen=True)
class RouterSnapshot:
    """Whole router state. `active_id` is the tutor role's pick (None when nothing can serve);
    `active_by_role` has each role's own pick."""

    active_id: str | None
    active_by_role: Mapping[ModelRole, str | None]
    backends: tuple[BackendView, ...]
