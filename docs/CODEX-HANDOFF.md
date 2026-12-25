# Handoff → Codex: Notebook Tutor

From: the Claude Code session that built phases 1–2 and took over model serving. Date: 2026-12-18.

**Goal:** a personal Socratic math tutor for the owner's ThinkPad T14s 2-in-1. A tutor panel sits
beside a stylus notebook. Handwriting is OCR'd to LaTeX, every step is graded by **deterministic
code, never an LLM**, and local models on the owner's DGX Spark (primary) and RTX 5070 desktop
(fallback) write the Socratic feedback. The long-term shape is a self-directed "PhD program" from
algebra up to frontier ML theory (`docs/design/CURRICULUM.md`).

**In plain terms:** the pen notebook and the math checker are done and heavily tested, and all four
model servers are live. Your next job is **Phase 3: reading the owner's handwriting into LaTeX**
and showing it in an "Ink read as" bar they can correct.

## 1. Read these first, in order

1. `CLAUDE.md` holds the project rules. It's named for Claude, but the rules apply to every agent:
   layout, **invariants**, commands.
2. `docs/adr/0001`–`0004` are the decisions. Don't cross a boundary without reading the ADR behind it.
3. `docs/handoff/HANDOFF.md` is the original product spec plus the 16 design screens (`screens/png`
   is the source of truth for the look).
4. `docs/design/CURRICULUM.md` covers the skill DAG, seminar loop, grading boundary and build order.
5. `docs/MODEL-SERVING-REQUEST.md` has the live serving status at the top, plus findings Phase 3
   must handle.
6. `backend/README.md` has the config, the **reason-code table** and the **Known limits**.

## 2. Current state

| Area | State |
|---|---|
| Phase 1 — pen notebook (frontend) | Done; tuned on the real pen |
| Phase 2 — verifier + router (backend) | Done; 6 adversarial review rounds; last one passed |
| Model serving (4 servers) | Live, owned by this project (`ops/serving/`) |
| Phase 3 — ink → LaTeX | **Next — yours** |
| Phases 4–6 | Not started (see CURRICULUM.md §8) |

**Git:** `main` is at `c8aef96` (phases 1–2). There's no remote. These changes are **uncommitted** in
the working tree, and they're tested and good:

- per-role model endpoints (tutor/ocr have separate URLs per machine) in `backend/src/notebook_tutor/{router,gateway,core,schemas,api}` with new tests
- the backend dev port moved **8000 → 8765** (`CLAUDE.md`, `backend/README.md`, `frontend/vite.config.ts`)
- `ops/serving/` holds the serving scripts (symlinked from `~/tutor-serving-ops`)
- `docs/MODEL-SERVING-REQUEST.md` and this file, plus the root `AGENTS.md`

The owner decides commits. Ask before committing, and before any push.

## 3. Verify the baseline before you change anything

```bash
cd backend && uv sync && uv run pytest -q          # expect: 1513 passed
uv run ruff check . && uv run ruff format --check . && uv run lint-imports   # 4 contracts kept
cd ../frontend && npm install && npm test && npm run lint && npm run format:check && npm run build   # 61 tests
python3 ~/dev/math-tutor/ops/serving/tutor_smoke.py spark desktop   # all four endpoints OK
```

Run the backend with `cd backend && uv run uvicorn notebook_tutor.main:app --reload --port 8765`.
For the frontend dev server, `npm run dev` on :5173 proxies `/api` to :8765. Open it on the 2-in-1
with `chromium --app=http://127.0.0.1:5173`.

`/api/v1/health` with the real `backend/.env` should show Spark and Desktop both `online`, with
both roles active on `spark`.

## 4. Invariants you must keep

These are spelled out in `CLAUDE.md` and the ADRs.

- **SymPy decides correctness. The LLM never does** (ADR 0003). It writes prose for a verdict code
  already produced.
- **One model seam.** Only `notebook_tutor.gateway` imports `openai`. import-linter enforces this.
- **The verifier is a strict, closed language.**
  - Our own reader lives in `backend/src/notebook_tutor/verifier/latex/`.
  - Anything ambiguous comes back `unparseable` with a reason. Nothing is ever guessed.
  - AST gate tests forbid `sympy.parsing`/`sympify`/`parse_expr`/`eval`, and any `Symbol` created
    outside `latex/context.py`.
  - The reader is the **only producer** of domain conditions (`latex/domain.py`).
- **Mastery, unlocks and scheduling are code** (ADR 0004).
- **Local inference only.** No cloud fallback. The owner is on a subscription, not per-request API billing.
- **No ink is ever lost.** Strokes persist to IndexedDB first.

**If you change the verifier:**
- Run the full suite. The four corpora of realistic correct student work in
  `backend/tests/verifier/corpora/` are the usability guard. They must stay green (0 false-incorrect).
- Get an **independent adversarial review** before calling it done. Every one of the six review
  rounds found real false-corrects. The method is the one used each round: hunt for wrong steps
  judged `correct`, and measure false-incorrect/unparseable rates on a *new* corpus.
- When a review finds a bug, fix the **class** at a chokepoint and add a gate. Don't patch the
  instance. See the review history in `git show c8aef96 --stat` and the verifier docstrings.

## 5. Model serving (you own it now)

| Host | Role | Container | Served id | Endpoint | Measured |
|---|---|---|---|---|---|
| Spark (llama.cpp, user service, shared with Aether) | tutor | `mistral-nano.service` | `mistral-5-nano` | `http://spark.taile769f6.ts.net:8000/v1` | 54 tok/s |
| Spark (vLLM `nvcr.io/nvidia/vllm:26.11-py3`) | ocr | `tutor-paddleocr` (`--trust-remote-code`) | `paddleocr-vl-1.8` | `:8001/v1` | 0.15–0.3 s |
| Desktop (llama.cpp, digest-pinned) | tutor | `tutor-gemma`, GPU, `-c 16384` | `gemma-4-12b-it` | `http://archlinux.taile769f6.ts.net:8080/v1` | 71–76 tok/s |
| Desktop | ocr | `tutor-paddleocr`, **CPU** | `paddleocr-vl-1.8` | `:8081/v1` | 0.4–1.0 s |

- **Scripts** (`ops/serving/`):
  - `tutor_spark_up.sh` and `tutor_desktop_up.sh` (re)start the servers. The desktop one takes
    `TUTOR_CTX=…`.
  - `*_fetch.sh` download the weights.
  - `tutor_smoke.py spark|desktop` runs the smoke test.
- **Access:** `ssh spark` and `ssh desktop` both work from the laptop.
- **Secrets:** the keys are in `~/.config/tutor-serving/api.key` on each host (mode 0600) and in
  `backend/.env` (git-ignored). **Never print or commit them.**
- **Network:** every server binds only to its tailnet IP, requires the key, and restarts with the host.

**Gotchas already hit:**
- **Desktop VRAM is tight.** The owner decided the desktop OCR runs on **CPU**. With that, VRAM is
  9.8/12.2 GB. Keep it under about 10.5 GB.
- **Container start order.** `tutor_desktop_up.sh` stops both containers before starting either.
  Starting the tutor while an old GPU OCR container still holds VRAM makes Gemma OOM and restart-loop.
- **Health checks.** The llama.cpp image's built-in HEALTHCHECK is hardwired to :8080, so the script
  passes `--health-cmd` per port.
- **Port 8000.** The owner's `~/.ssh/config` `Host spark` has `LocalForward 8000` and `11000`. A
  long-lived ssh holds laptop :8000, which is why the backend runs on 8765. It also prints
  harmless `channel N: open failed` noise on every `ssh spark`. Don't edit the owner's ssh config
  without asking.
- **Spark tutor.** Mistral 5 Nano takes about 50 s to load. It always thinks before it answers, and
  that counts towards `max_tokens`, so the gateway adds `TUTOR_THINKING_TOKENS`. The old Qwen container
  is stopped, not deleted. Only one of the two can use port 8000.

## 6. Phase 3 — ink → LaTeX (your next task)

**What the OCR actually does today.** Measured on rendered formulas; details in MODEL-SERVING-REQUEST.md.

- The output is wrapped in `\[ … \]` and adds redundant `{…}` groups, for example
  `{\frac{d}{dx}}{\sqrt{x^{2}+1}}`. The strict reader rejects both as is.
- **Primes are lost or mangled.** `f'(x)` comes back as `f(x)` at temperature 0, and as `\dot{f}` or
  `\acute{f}` at default sampling. The verifier treats labels as claims, so `f(x) = 2x…` for a
  derivative is graded `incorrect`. Treat this as a correctness hazard, not cosmetics.
- The prompt is `"Formula Recognition:"` with the image as an `image_url` data-URI part. Use temperature 0.
- Both tutor models **reason by default** and return empty `content` unless the request sends
  `"chat_template_kwargs": {"enable_thinking": false}`. That matters in Phase 4, and anywhere you
  call the tutor role.

**Build:**

1. **`POST /api/v1/ink`** (backend).
   - Input: the PNG crop of the changed line(s) plus the problem context.
   - Call the **ocr** role through the gateway (router picks the host; failover is per role) at
     temperature 0.
   - Return the raw LaTeX, the normalized LaTeX, and a confidence plus flags.
   - Confidence can come from token logprobs (vLLM `logprobs`, llama.cpp `n_probs`); verify that
     both servers return them before relying on it.
   - Use Pydantic schemas with size limits on the image and the existing error envelope.
2. **OCR-output normalizer**, deterministic, as its own module ahead of the reader.
   - It strips display delimiters and unwraps redundant brace groups.
   - It must **never change meaning**. Test it on real outputs and make it idempotent.
   - Anything it can't normalize confidently is passed through, so the reader rejects it honestly.
   - Do **not** "repair" primes silently. Instead, flag risk: an unprimed function label on a
     differentiate problem, or `\dot`/`\acute` on a label letter, sets `needs_confirmation` so the UI
     asks.
3. **Frontend "Ink read as" bar + "Fix reading"** (screens 01/02).
   - Show the KaTeX preview and the confidence.
   - Fix reading opens editable LaTeX. Only **confirmed** LaTeX goes to `/check`.
   - The crop export already exists: `frontend/src/features/notebook/render/exportCrop.ts`
     (`exportStrokesPng`).
4. **Trigger cadence** from the handoff: on every pen lift when the active OCR host is the Spark;
   only on "Check my work" when it is the Desktop. The pill and `/health` already expose
   `active_roles`.
5. **OCR eval set before tuning anything.**
   - Collect real crops of the owner's handwriting. The notebook stores vector strokes in
     IndexedDB, so you can render them.
   - Hand-label them, then measure exact match after normalization, plus the prime-loss rate.
   - The fallback if PaddleOCR underperforms on handwriting is the tutor model's own vision. Both
     tutors are multimodal, so no serving change is needed.

**Done when:**
- `/ink` works against both hosts.
- Failover works: kill the Spark OCR container and the desktop answers.
- The normalizer has property tests.
- The eval-set numbers are reported.
- The bar is verified in the real Chromium window on the 2-in-1 with the pen.

## 7. Owner preferences that matter here

- **Decisions.** You own pedagogy, product and verifier-semantics decisions. Research, decide,
  state the reasoning briefly, and proceed. Ask the owner only about hardware facts, sudo or
  system/input config, commits and pushes, and scope or priority.
- **Communication.** Be direct and fact-check yourself. When you ask a question, give the framing
  first. Run the real thing; don't trust "tests pass" for UI.
- **Pen.** The pen is a Wacom HID on GNOME Wayland in Chromium 159. Pressure ceiling is 0.3, with a
  floor and gamma curve (`input/palmRejection.ts`). Eraser = side button (`buttons & 32`), barrel =
  right-click → lasso. Feather-light touches don't register at all; that's hardware and libinput,
  not the app.
- **Docs.** Markdown filenames are UPPERCASE. Format with Prettier/Black/ruff, and never bypass hooks.

## 8. Loose ends

- **Port 4173.** A `vite preview` server and a Chromium app window may still be running, started by
  the previous session. They stop when that session ends. Run your own with `npm run dev`.
- **Known limits.** See `backend/README.md` § Known limits:
  - rule misuse that yields an equivalent equation is accepted;
  - trig equations need a problem-level `interval`;
  - some identities stay `unproven`.
- **Verifier gaps by tier.** See `CURRICULUM.md` §7: matrices (linear algebra), `sympy.stats`
  (probability), ODEs.
