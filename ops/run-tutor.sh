#!/usr/bin/env bash
# Open Notebook Tutor on the 2-in-1: start the backend on :8765 if it isn't running (it serves the
# built app and talks to the model servers), then open the Chromium app window — or focus it if it
# is already open. Bound to Super+Shift+T in Hyprland (hosts/3ntropy.lua); also in the app launcher.
set -euo pipefail

REPO="$HOME/dev/math-tutor"
PORT=8765
HEALTH="http://127.0.0.1:$PORT/api/v1/health"
PROFILE="$HOME/.local/share/notebook-tutor/chromium-profile"
LOG="$HOME/.cache/notebook-tutor-backend.log"
WINDOW_CLASS="chrome-127.0.0.1__-Default"

notify() { command -v notify-send >/dev/null && notify-send "Notebook Tutor" "$1" || echo "$1" >&2; }

if ! curl -sf -m2 "$HEALTH" >/dev/null; then
    if [ ! -f "$REPO/frontend/dist/index.html" ]; then
        notify "The app isn't built yet: run 'npm run build' in $REPO/frontend."
        exit 1
    fi
    mkdir -p "$(dirname "$LOG")"
    (cd "$REPO/backend" && setsid nohup uv run uvicorn notebook_tutor.main:app \
        --host 127.0.0.1 --port "$PORT" --log-level warning >"$LOG" 2>&1 &)
    for _ in $(seq 1 60); do curl -sf -m2 "$HEALTH" >/dev/null && break; sleep 0.5; done
    if ! curl -sf -m2 "$HEALTH" >/dev/null; then
        notify "The backend didn't start. See $LOG"
        exit 1
    fi
fi

if command -v hyprctl >/dev/null && hyprctl clients -j | grep -q "\"class\": \"$WINDOW_CLASS\""; then
    hyprctl dispatch "hl.dsp.focus({ window = \"class:^$WINDOW_CLASS\$\" })" >/dev/null
    exit 0
fi

mkdir -p "$PROFILE"
setsid chromium --app="http://127.0.0.1:$PORT/" --user-data-dir="$PROFILE" \
    --no-first-run --no-default-browser-check >/dev/null 2>&1 &
