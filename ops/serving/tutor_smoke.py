"""Smoke-test the Notebook Tutor endpoints from the 3ntropy laptop (reads backend/.env; never prints keys).

Usage: python3 tutor_smoke.py [spark|desktop] ...
"""

import base64
import json
import pathlib
import sys
import time
import urllib.request

ENV = pathlib.Path.home() / "dev/math-tutor/backend/.env"
env = dict(
    line.split("=", 1) for line in ENV.read_text().splitlines() if "=" in line and not line.startswith("#")
)


def call(url, key, body=None, timeout=300):
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r), time.time() - t0


def formula_png() -> str:
    # A rendered formula (f'(x) = 2x e^{3x} + 3x^2 e^{3x}). The old typed-text image ("x^2 + 3x - 4")
    # was not a formula, so OCR output on it was meaningless (2026-12-18).
    return base64.b64encode((pathlib.Path(__file__).parent / "formula_test.png").read_bytes()).decode()


for host in sys.argv[1:] or ["spark", "desktop"]:
    H = host.upper()
    key = env[f"TUTOR_{H}_API_KEY"]
    for role in ("TUTOR", "OCR"):
        base, model = env[f"TUTOR_{H}_{role}_BASE_URL"], env[f"TUTOR_{H}_{role}_MODEL"]
        try:
            models, _ = call(f"{base}/models", key, timeout=20)
            ids = [m["id"] for m in models.get("data", [])]
            print(f"{host} {role.lower()}: /models -> {ids}  expected={model} {'OK' if model in ids else 'MISMATCH'}")
            if role == "TUTOR":
                body = {"model": model, "messages": [{"role": "user", "content": "Count from 1 to 40 separated by spaces."}],
                        "max_tokens": 200, "chat_template_kwargs": {"enable_thinking": False}}
                out, dt = call(f"{base}/chat/completions", key, body)
                toks = out.get("usage", {}).get("completion_tokens", 0)
                ok = {"model": model, "messages": [{"role": "user", "content": "Reply with OK."}], "max_tokens": 64, "chat_template_kwargs": {"enable_thinking": False}}
                o2, _ = call(f"{base}/chat/completions", key, ok)
                txt = (o2["choices"][0]["message"].get("content") or "").strip()[:40]
                print(f"   reply={txt!r}  speed={toks / dt:.1f} tok/s ({toks} tokens in {dt:.1f}s)")
            else:
                body = {"model": model, "max_tokens": 128, "messages": [{"role": "user", "content": [
                    {"type": "image_url", "image_url": {"url": "data:image/png;base64," + formula_png()}},
                    {"type": "text", "text": "Formula Recognition:"}]}]}
                out, dt = call(f"{base}/chat/completions", key, body)
                txt = (out["choices"][0]["message"].get("content") or "").strip()[:80]
                print(f"   ocr={txt!r}  latency={dt:.2f}s")
        except Exception as exc:  # noqa: BLE001
            print(f"{host} {role.lower()}: FAILED {type(exc).__name__}: {str(exc)[:160]}")
