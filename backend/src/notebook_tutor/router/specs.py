"""Backend list sources: settings defaults (Spark, Desktop) or a YAML file."""

from pathlib import Path
from typing import Annotated

import yaml
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError

from notebook_tutor.router.models import BackendSpec, Endpoint, ModelRole

BackendId = Annotated[str, StringConstraints(pattern=r"^[a-z0-9][a-z0-9_-]{0,31}$")]


class EndpointEntry(BaseModel):
    """`{base_url, model}` of one served model (a missing base_url keeps it listed but unused)."""

    model_config = ConfigDict(extra="forbid")

    base_url: str | None = Field(default=None, pattern=r"^https?://\S+$")
    model: str = Field(min_length=1, max_length=200)


class EndpointsEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tutor: EndpointEntry
    ocr: EndpointEntry


class BackendEntry(BaseModel):
    """One YAML entry: `{id, label, endpoints: {tutor: {base_url, model}, ocr: {...}}, enabled}`."""

    model_config = ConfigDict(extra="forbid")

    id: BackendId
    label: str = Field(min_length=1, max_length=40)
    endpoints: EndpointsEntry
    enabled: bool = True


def load_specs_from_yaml(path: Path) -> list[BackendSpec]:
    """Parse `backends:` from a YAML file; raises ValueError with the path on any problem."""
    try:
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
        entries = [BackendEntry.model_validate(item) for item in document["backends"]]
    except (OSError, yaml.YAMLError, KeyError, TypeError, ValidationError) as error:
        raise ValueError(f"invalid backends file {path}: {error}") from error
    return [
        BackendSpec(
            e.id,
            e.label,
            {
                ModelRole.TUTOR: Endpoint(e.endpoints.tutor.base_url, e.endpoints.tutor.model),
                ModelRole.OCR: Endpoint(e.endpoints.ocr.base_url, e.endpoints.ocr.model),
            },
            enabled=e.enabled,
        )
        for e in entries
    ]
