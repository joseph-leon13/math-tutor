"""Serve the built SPA at `/` with history-API fallback; API routes always take precedence."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse, Response

from notebook_tutor.core.exceptions import NotFoundError


def install_frontend(app: FastAPI, dist_dir: Path) -> None:
    """Register the catch-all AFTER the API router so `/api/v1/*` matches first."""
    index = dist_dir / "index.html"
    root = dist_dir.resolve()

    if not index.is_file():

        @app.get("/", include_in_schema=False)
        async def frontend_missing() -> JSONResponse:
            return JSONResponse(
                {
                    "message": "frontend not built",
                    "hint": f"run `npm run build` in frontend/ (expected {dist_dir})",
                    "api": "/api/v1/health",
                }
            )

        return

    @app.get("/{path:path}", include_in_schema=False)
    async def serve_frontend(path: str) -> Response:
        if path == "api" or path.startswith("api/"):
            raise NotFoundError(f"no such API route: /{path}")
        candidate = (root / path).resolve()
        if path and candidate.is_file() and candidate.is_relative_to(root):
            return FileResponse(candidate)
        return FileResponse(index)
