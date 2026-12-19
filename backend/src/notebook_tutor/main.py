"""ASGI entry point: `uvicorn notebook_tutor.main:app`. Tests build their own app."""

from notebook_tutor.container import create_app

app = create_app()
