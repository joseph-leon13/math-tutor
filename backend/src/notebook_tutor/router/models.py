"""Router value types: backend specs, statuses, snapshots (ADR 0002)."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum


class BackendStatus(StrEnum):
    ONLINE = "online"
    OFFLINE = "offline"
    AWAY = "away"
    UNKNOWN = "unknown"


class ModelRole(StrEnum):
    """What a caller asks for; the router maps it to a backend + model name."""

    TUTOR = "tutor"
    OCR = "ocr"


@dataclass(frozen=True)
class BackendSpec:
    """Static description of one backend (from settings/YAML); runtime flags live in the policy."""

    id: str
    label: str
    base_url: str | None
    models: Mapping[str, str]
    enabled: bool = True
    api_key: str | None = field(default=None, repr=False)


@dataclass(frozen=True)
class ProbeResult:
    """One health probe: did `GET {base_url}/models` answer, and how fast."""

    ok: bool
    latency_ms: float | None = None


@dataclass(frozen=True)
class BackendView:
    """Spec + live state, as shown by /health and /backends."""

    id: str
    label: str
    base_url: str | None
    models: Mapping[str, str]
    enabled: bool
    away_for_repair: bool
    status: BackendStatus
    latency_ms: float | None


@dataclass(frozen=True)
class RouterSnapshot:
    """Whole router state; `active_id` is None when no backend can serve right now."""

    active_id: str | None
    backends: tuple[BackendView, ...]
