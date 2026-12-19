#!/usr/bin/env python3
"""Start missing local services and open the original Chromium notebook origin."""

import argparse
import json
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "http://127.0.0.1:4173"
API = "http://127.0.0.1:8765"


def ready(origin: str) -> bool:
    try:
        with urllib.request.urlopen(origin + "/api/v1/health", timeout=2) as response:
            status = json.load(response)
        return "ocr" in status["router"]["active_roles"]
    except (urllib.error.URLError, TimeoutError, ValueError, KeyError, TypeError):
        return False


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Check both services without launching"
    )
    args = parser.parse_args()
    if args.check:
        if not (ready(API) and ready(ORIGIN)):
            raise SystemExit("Tutor or preview unavailable")
        print("Notebook Tutor ready at " + ORIGIN)
        return
    children = []
    try:
        for origin, folder, cmd in [
            (
                API,
                "backend",
                [
                    ".venv/bin/uvicorn",
                    "notebook_tutor.main:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    "8765",
                ],
            ),
            (
                ORIGIN,
                "frontend",
                [
                    "node",
                    "node_modules/vite/bin/vite.js",
                    "preview",
                    "--host",
                    "127.0.0.1",
                    "--strictPort",
                    "--port",
                    "4173",
                ],
            ),
        ]:
            if ready(origin):
                continue
            if folder == "frontend" and not (ROOT / folder / "dist/index.html").is_file():
                subprocess.run(["npm", "run", "build"], cwd=ROOT / folder, check=True)
            child = subprocess.Popen(cmd, cwd=ROOT / folder)
            children.append(child)
            deadline = time.monotonic() + 30
            while not ready(origin):
                if child.poll() is not None or time.monotonic() > deadline:
                    raise SystemExit("Startup failed for " + origin)
                time.sleep(0.25)
        subprocess.Popen(["chromium", "--app=" + ORIGIN + "/"])
        if children:
            print("Leave this terminal open. Ctrl+C stops services started here.")
            while all(child.poll() is None for child in children):
                time.sleep(1)
            raise SystemExit("A local service exited")
    except KeyboardInterrupt:
        pass
    finally:
        for child in reversed(children):
            if child.poll() is None:
                child.terminate()
                child.wait(timeout=15)


if __name__ == "__main__":
    main()
