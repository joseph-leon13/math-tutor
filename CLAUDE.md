# Notebook Tutor

Personal Socratic math tutor (Algebra, Calculus 1–4, Linear algebra, Statistics): tutor panel on
one side, stylus notebook on the other. Product spec + designs: `docs/handoff/HANDOFF.md` (the
original handoff; its "Windows / Tauri or Electron" assumption is superseded by ADR 0001).

## Layout

- `backend/` — uv project, src layout (`src/notebook_tutor/`). FastAPI + pydantic-settings, SymPy
  verifier, Spark → Desktop model router, SQLite. Serves `frontend/dist` at `/` when built.
- `frontend/` — Vite + React + TypeScript pen notebook client. Talks to `/api/v1/*`.
- `docs/handoff/` — designs (`screens/png` = source of truth for the look, `screens/html` = copyable
  markup, `design/tokens.css` = every color for light + dark).
- `docs/adr/` — architecture decisions. Read them before changing a boundary.
- `docs/design/CURRICULUM.md` — skill DAG (3 tiers), mastery gate, seminar loop, FSRS, Seminar tab,
  verifier coverage per tier, and the build order after Phase 2.

## Invariants (load-bearing — do not relax)

1. **SymPy decides correctness. The LLM never does.** `/check` is deterministic; the LLM only writes
   the Socratic message for a verdict SymPy already produced (ADR 0003).
2. **One model seam.** Only `notebook_tutor.gateway` may import `openai` / model SDKs; enforced by
   import-linter (ADR 0002). Everything else asks the router for a backend by role.
3. **Local only.** Inference runs on the owner's DGX Spark (primary) and desktop RTX 5070 (fallback)
   over LAN/Tailscale. No public ports, no cloud provider (keep the slot open).
4. **Mastery, unlocks and scheduling are code.** Free-text answers are graded by LLM rubric-point
   extraction → deterministic scorer; code cells run in-browser (Pyodide) and are graded by
   assertions (ADR 0004).
5. **No ink is ever lost** on backend failover — strokes are persisted client-side first.

## Commands

```bash
# backend
cd backend && uv sync && uv run uvicorn notebook_tutor.main:app --reload --port 8000
cd backend && uv run pytest && uv run ruff check . && uv run ruff format --check . && uv run lint-imports
# frontend (dev server proxies /api → 127.0.0.1:8000)
cd frontend && npm install && npm run dev
cd frontend && npm run build && npm run lint && npm run format:check
```

Open the client as an app window on the 2-in-1: `chromium --app=http://127.0.0.1:5173`.

## Target hardware

Client: ThinkPad T14s 2-in-1 Gen 1, Arch Linux, GNOME on Wayland, Wacom HID pen, Chromium.
Backends: DGX Spark (vLLM, OpenAI-compatible), desktop RTX 5070 12 GB (llama.cpp server).
