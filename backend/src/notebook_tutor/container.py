"""Composition root: builds the app, wires settings -> router -> gateway -> poller -> verifier."""

import asyncio
import logging
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from notebook_tutor import __version__
from notebook_tutor.api.errors import install_exception_handlers
from notebook_tutor.api.static import install_frontend
from notebook_tutor.api.v1.router import api_router
from notebook_tutor.core.config import Settings, get_settings
from notebook_tutor.db.compute import restore_preferences
from notebook_tutor.db.migrate import upgrade
from notebook_tutor.gateway import Gateway
from notebook_tutor.router import BackendSpec, Endpoint, HealthPoller, ModelRole, RouterPolicy
from notebook_tutor.router.specs import load_specs_from_yaml
from notebook_tutor.runner import CheckRunner, SandboxRunner
from notebook_tutor.verifier.sandbox import VerifierSandbox


def default_backend_specs(settings: Settings) -> list[BackendSpec]:
    """Spark first, desktop second; base URLs only from settings (nothing public by default)."""

    def secret(value) -> str | None:
        return value.get_secret_value() if value else None

    return [
        BackendSpec(
            "spark",
            "Spark",
            {
                ModelRole.TUTOR: Endpoint(
                    settings.spark_tutor_base_url, settings.spark_tutor_model
                ),
                ModelRole.OCR: Endpoint(settings.spark_ocr_base_url, settings.spark_ocr_model),
            },
            api_key=secret(settings.spark_api_key),
        ),
        BackendSpec(
            "desktop",
            "Desktop 5070",
            {
                ModelRole.TUTOR: Endpoint(
                    settings.desktop_tutor_base_url, settings.desktop_tutor_model
                ),
                ModelRole.OCR: Endpoint(settings.desktop_ocr_base_url, settings.desktop_ocr_model),
            },
            api_key=secret(settings.desktop_api_key),
        ),
    ]


def create_app(
    settings: Settings | None = None,
    *,
    check_runner: CheckRunner | None = None,
    start_poller: bool = True,
) -> FastAPI:
    """Build the FastAPI app. Tests pass their own settings/runner and may disable the poller."""
    settings = settings or get_settings()
    logging.basicConfig(level=settings.log_level)
    specs = (
        load_specs_from_yaml(settings.backends_config_path)
        if settings.backends_config_path
        else default_backend_specs(settings)
    )
    policy = RouterPolicy(
        specs, clock=time.monotonic, down_after_seconds=settings.down_after_seconds
    )
    gateway = Gateway(
        policy,
        probe_timeout_seconds=settings.health_probe_timeout_seconds,
        model_timeout_seconds=settings.model_timeout_seconds,
        tutor_thinking_tokens=settings.tutor_thinking_tokens,
    )
    poller = HealthPoller(policy, gateway.probe, settings.health_poll_seconds)
    runner = check_runner or SandboxRunner(
        VerifierSandbox(
            step_timeout_seconds=settings.verifier_step_timeout_seconds,
            total_budget_seconds=settings.verifier_total_budget_seconds,
        )
    )

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        await asyncio.to_thread(upgrade, settings.database_url)
        await restore_preferences(settings.database_path, policy)
        if start_poller:
            poller.start()
        try:
            yield
        finally:
            await poller.stop()
            await gateway.aclose()
            await runner.aclose()

    app = FastAPI(title="Notebook Tutor", version=__version__, lifespan=lifespan)
    app.state.settings = settings
    app.state.policy = policy
    app.state.gateway = gateway
    app.state.check_runner = runner
    install_exception_handlers(app)
    app.include_router(api_router)
    install_frontend(app, settings.frontend_dist_dir)
    return app
