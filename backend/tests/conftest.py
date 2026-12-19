"""Shared fixtures: settings isolated from the real .env, an app with fakes, a fake clock."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from notebook_tutor.container import create_app
from notebook_tutor.core.config import Settings
from notebook_tutor.runner import InlineRunner


class FakeClock:
    """Manually advanced monotonic clock so router tests never sleep."""

    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        _env_file=None,
        database_path=tmp_path / "tutor.sqlite3",
        frontend_dist_dir=tmp_path / "no-dist",
        spark_tutor_base_url="http://spark.invalid:8000/v1",
        spark_ocr_base_url="http://spark.invalid:8001/v1",
        desktop_tutor_base_url="http://desktop.invalid:8080/v1",
        desktop_ocr_base_url="http://desktop.invalid:8081/v1",
    )


@pytest.fixture
def client(settings: Settings):
    app = create_app(settings, check_runner=InlineRunner(), start_poller=False)
    with TestClient(app) as test_client:
        yield test_client
