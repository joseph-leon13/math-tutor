"""Private replay backend. Invoked from pen_replay.mjs with the backend venv."""

import socket
import sys
from pathlib import Path

import uvicorn

from notebook_tutor.container import create_app
from notebook_tutor.core.config import Settings


def main(workspace: Path) -> None:
    database = workspace / "replay.sqlite3"
    frontend = workspace / "dist"
    if database.exists() or not (frontend / "index.html").is_file():
        raise RuntimeError("Replay requires a fresh database path and built app.")
    # Explicit init arguments take precedence over both .env and the environment.
    settings = Settings(database_path=database, frontend_dist_dir=frontend, log_level="WARNING")
    if settings.database_path != database or settings.frontend_dist_dir != frontend:
        raise RuntimeError("Replay isolation check failed.")
    app = create_app(settings)
    server = uvicorn.Server(uvicorn.Config(app, access_log=False, log_level="warning"))
    # Keep the same bound socket from allocation through shutdown. There is no
    # check-then-bind race or fallback to a running development server.
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        (workspace / "port").write_text(str(listener.getsockname()[1]))
        server.run(sockets=[listener])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
