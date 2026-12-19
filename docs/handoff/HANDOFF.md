# Notebook Tutor — build handoff (for Claude Code / Codex CLI)

A personal math tutor for a Windows 2-in-1 with a stylus. Tutor on one side, pen notebook on the other. The tutor reads your handwriting live, checks each step, and teaches Socratically (questions first, answers last). Subjects: Algebra, Calculus 1–4, Linear algebra, Statistics.

Inference runs ONLY on the owner's machines: **DGX Spark first, desktop RTX 5070 (12 GB) as fallback**. No cloud for now (keep a provider slot open for later).

## What's in this folder
- `screens/png/` — 16 renders (8 screens × light/dark). Source of truth for the look.
- `screens/html/` — the same screens as static HTML (open in a browser; fonts included). Copy markup/styles from these.
- `design/tokens.css`, `design/tokens.json` — every color for light + dark (space-grey dark), fonts, radii.
- `design/canvas-source/` — original design files (reference only).

| # | Screen | Notes |
|---|---|---|
| 01 | Session, landscape | Tutor left (540px), notebook right. Steps get ✓ badges in the margin. "Ink read as" bar with Fix reading. |
| 02 | Feedback, landscape | Wrong step circled in orange on the page; tutor asks a question; numeric check (your expr vs finite difference); 3-rung hint ladder. |
| 03/04 | Same, portrait | Tutor is a collapsible top drawer; notebook full width below. |
| 05 | Home / mastery map | 7 subject cards with per-skill bars; spaced review; weekly minutes; recent notebook pages. |
| 06 | Drill picker | Subject → topics → 30-min plan (0–5 claim, 5–15 linear algebra, 15–22 calculus, 22–30 stats); work mode; difficulty. |
| 07/08 | Settings › Compute | Ordered backends (Spark, Desktop), status, models, VRAM meter, fallback rules, check cadence, "local only". |

Header everywhere: compute switcher pill (e.g. "Spark · 42 ms" or "Desktop 5070 · Spark offline"), opens Settings.

## Architecture
```
2-in-1 laptop (client)                     Router service (desktop, always on)
  Tauri or Electron app  ── HTTP/WS ──▶    FastAPI: /ink /check /tutor /health
  - pen canvas (Pointer Events,            - picks backend: Spark → Desktop
    pressure, palm rejection)              - SymPy/NumPy verifier
  - stroke store per page                  - SQLite: attempts, mastery, review queue
  - sends ink crop on pen lift / Check
                                           Backends (OpenAI-compatible APIs)
                                           - Spark: vLLM, Qwen3.6-35B-A3B NVFP4 (vision)
                                           - Desktop 5070: llama.cpp server, Gemma 4 12B Q4_K_M (vision)
                                           - Both: small image→LaTeX model (e.g. a ~0.8B formula OCR)
```
Network: LAN or Tailscale only. No public ports.

### Core loop
1. Pen lift (Spark) or tap Check (Desktop) → client crops the changed line(s) → `POST /ink` → LaTeX + confidence → shown in the "Ink read as" bar; user can fix it.
2. `POST /check {problem_id, steps_latex[]}` → **SymPy decides correctness** (equivalence, plus numeric spot checks at a few x values). The LLM never decides right/wrong.
3. `POST /tutor {state, verdict, hint_level}` → LLM writes the Socratic message / hint for that verdict. System prompt: never give the answer unless hint_level = 3.
4. Log attempt → update mastery (hint use lowers credit) → schedule spaced review.

### Router rules (from Settings)
- Try backends in user order; health check every 5 s; switch after N s with no answer (default 10).
- "Away for repair" flag stops retries. Return to the Spark when it's back, after the current problem.
- Check cadence "Match the machine": every pen lift on the Spark, only on Check on the Desktop.

## Build phases (each phase ends with something usable — stop anywhere)
1. **Pen notebook**: client shell, theme tokens (light/dark), landscape + portrait layouts, pen/highlighter/eraser/lasso, undo, pages saved locally. No AI.
2. **Router + verifier**: FastAPI router with `/health`, the backend list, and fallback; SymPy `/check` on typed LaTeX. Unit tests for equivalence edge cases.
3. **Ink reading**: `/ink` with the formula OCR model; "Ink read as" bar + Fix reading.
4. **Tutor panel**: problem card, live step list, Socratic messages, 3-rung hint ladder, feedback state (circle + flag on the page).
5. **Mastery + drills**: SQLite schema, mastery map, drill picker, problem generator (LLM writes problems; SymPy verifies the answer key before showing).
6. **Settings › Compute** screen wired to the router.

## Acceptance checks
- Every interactive target ≥ 44 px; works with pen, touch and mouse.
- Text contrast ≥ 4.5:1 in both themes.
- Kill the Spark mid-session → the app switches to the Desktop within the timeout, the pill updates, and no ink is lost.
- A wrong derivative (e.g. a missing chain-rule factor) is always flagged by SymPy even if the LLM says it's fine.
