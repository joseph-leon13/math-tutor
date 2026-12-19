"""Request/response bodies for /health and /backends."""

from pydantic import BaseModel, ConfigDict, Field, model_validator

from notebook_tutor.router import BackendStatus, BackendView, RouterSnapshot


class BackendOut(BaseModel):
    id: str
    label: str
    base_url: str | None
    models: dict[str, str]
    enabled: bool
    away_for_repair: bool
    status: BackendStatus
    latency_ms: float | None

    @classmethod
    def from_view(cls, view: BackendView) -> "BackendOut":
        return cls(
            id=view.id,
            label=view.label,
            base_url=view.base_url,
            models=dict(view.models),
            enabled=view.enabled,
            away_for_repair=view.away_for_repair,
            status=view.status,
            latency_ms=None if view.latency_ms is None else round(view.latency_ms, 1),
        )


class ActiveBackendOut(BaseModel):
    id: str
    label: str
    latency_ms: float | None


class RouterOut(BaseModel):
    """What the compute pill renders: `active` plus every backend's status."""

    active: ActiveBackendOut | None
    backends: list[BackendOut]

    @classmethod
    def from_snapshot(cls, snapshot: RouterSnapshot) -> "RouterOut":
        backends = [BackendOut.from_view(view) for view in snapshot.backends]
        active = next((b for b in backends if b.id == snapshot.active_id), None)
        return cls(
            active=None
            if active is None
            else ActiveBackendOut(id=active.id, label=active.label, latency_ms=active.latency_ms),
            backends=backends,
        )


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str
    router: RouterOut


class BackendsResponse(BaseModel):
    active_id: str | None
    backends: list[BackendOut]


class BackendPatch(BaseModel):
    """Partial update; `order` is the zero-based target position in the priority list."""

    model_config = ConfigDict(extra="forbid")

    enabled: bool | None = None
    away_for_repair: bool | None = None
    order: int | None = Field(default=None, ge=0, le=64)

    @model_validator(mode="after")
    def _at_least_one_field(self) -> "BackendPatch":
        if self.enabled is None and self.away_for_repair is None and self.order is None:
            raise ValueError("provide at least one of enabled, away_for_repair, order")
        return self
