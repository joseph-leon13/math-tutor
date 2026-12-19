"""Request/response bodies for /health and /backends."""

from pydantic import BaseModel, ConfigDict, Field, model_validator

from notebook_tutor.router import BackendStatus, BackendView, RouterSnapshot


class EndpointOut(BaseModel):
    base_url: str | None
    model: str


class RoleOut(BaseModel):
    """One role of one backend: its own status/latency and, when down, why."""

    status: BackendStatus
    latency_ms: float | None
    detail: str | None


def _round(latency_ms: float | None) -> float | None:
    return None if latency_ms is None else round(latency_ms, 1)


class BackendOut(BaseModel):
    """`status`/`latency_ms` are the tutor role's (online iff it is); `roles` has both roles."""

    id: str
    label: str
    endpoints: dict[str, EndpointOut]
    enabled: bool
    away_for_repair: bool
    status: BackendStatus
    latency_ms: float | None
    roles: dict[str, RoleOut]

    @classmethod
    def from_view(cls, view: BackendView) -> "BackendOut":
        return cls(
            id=view.id,
            label=view.label,
            endpoints={
                role.value: EndpointOut(base_url=ep.base_url, model=ep.model)
                for role, ep in view.endpoints.items()
            },
            enabled=view.enabled,
            away_for_repair=view.away_for_repair,
            status=view.status,
            latency_ms=_round(view.latency_ms),
            roles={
                role.value: RoleOut(
                    status=rv.status, latency_ms=_round(rv.latency_ms), detail=rv.detail
                )
                for role, rv in view.roles.items()
            },
        )


class ActiveBackendOut(BaseModel):
    id: str
    label: str
    latency_ms: float | None


class RouterOut(BaseModel):
    """What the compute pill renders: `active` (the tutor role's pick) plus every backend's
    status; `active_roles` has each role's own pick."""

    active: ActiveBackendOut | None
    active_roles: dict[str, str | None]
    backends: list[BackendOut]

    @classmethod
    def from_snapshot(cls, snapshot: RouterSnapshot) -> "RouterOut":
        backends = [BackendOut.from_view(view) for view in snapshot.backends]
        active = next((b for b in backends if b.id == snapshot.active_id), None)
        return cls(
            active=None
            if active is None
            else ActiveBackendOut(id=active.id, label=active.label, latency_ms=active.latency_ms),
            active_roles={role.value: pick for role, pick in snapshot.active_by_role.items()},
            backends=backends,
        )


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str
    router: RouterOut


class BackendsResponse(BaseModel):
    active_id: str | None
    active_roles: dict[str, str | None]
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
