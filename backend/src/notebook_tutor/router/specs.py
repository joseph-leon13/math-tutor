"""Backend list sources: settings defaults (Spark, Desktop) or a YAML file."""

from pathlib import Path
from typing import Annotated

import yaml
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, ValidationError

from notebook_tutor.router.models import BackendSpec

BackendId = Annotated[str, StringConstraints(pattern=r"^[a-z0-9][a-z0-9_-]{0,31}$")]


class BackendEntry(BaseModel):
    """One YAML entry: `{id, label, base_url, models: {tutor, ocr}, enabled}`."""

    model_config = ConfigDict(extra="forbid")

    id: BackendId
    label: str = Field(min_length=1, max_length=40)
    base_url: str | None = Field(default=None, pattern=r"^https?://\S+$")
    models: dict[str, str]
    enabled: bool = True


def load_specs_from_yaml(path: Path) -> list[BackendSpec]:
    """Parse `backends:` from a YAML file; raises ValueError with the path on any problem."""
    try:
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
        entries = [BackendEntry.model_validate(item) for item in document["backends"]]
    except (OSError, yaml.YAMLError, KeyError, TypeError, ValidationError) as error:
        raise ValueError(f"invalid backends file {path}: {error}") from error
    return [
        BackendSpec(e.id, e.label, e.base_url, dict(e.models), enabled=e.enabled) for e in entries
    ]
