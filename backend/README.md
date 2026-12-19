# Notebook Tutor backend

FastAPI + SymPy verifier + in-process Spark -> Desktop model router + SQLite. Python 3.12, uv.

## Run

```bash
uv sync
cp .env.example .env            # set TUTOR_SPARK_BASE_URL / TUTOR_DESKTOP_BASE_URL
uv run tutor-migrate            # creates data/tutor.sqlite3 (Alembic, forward-only)
uv run uvicorn notebook_tutor.main:app --reload --port 8000
```

`../frontend/dist` is served at `/` when it exists at startup (restart after `npm run build`);
otherwise `/` returns a JSON hint. API: `GET /api/v1/health`, `GET|PATCH /api/v1/backends[/{id}]`,
`POST /api/v1/check`.

## Check

```bash
uv run ruff check . && uv run ruff format --check . && uv run lint-imports
uv run pytest
```

## Config (env prefix `TUTOR_`)

The `.env` file **beats** the shell environment (like `load_dotenv(override=True)`).
`LOG_LEVEL`, `DATABASE_PATH`, `FRONTEND_DIST_DIR`, `SPARK_BASE_URL`, `SPARK_API_KEY`,
`SPARK_TUTOR_MODEL`, `SPARK_OCR_MODEL`, `DESKTOP_*` (same four), `BACKENDS_CONFIG_PATH` (YAML
replacing the two defaults: `backends: [{id, label, base_url, models: {tutor, ocr}, enabled}]`),
`HEALTH_POLL_SECONDS` (5), `DOWN_AFTER_SECONDS` (10), `HEALTH_PROBE_TIMEOUT_SECONDS`,
`MODEL_TIMEOUT_SECONDS`, `VERIFIER_SANDBOX`, `VERIFIER_STEP_TIMEOUT_SECONDS` (8),
`VERIFIER_TOTAL_BUDGET_SECONDS` (30). A backend without a base URL stays listed as `unknown`.

## Verifier notes

LaTeX is read by our own strict reader (`src/notebook_tutor/verifier/latex/`) for a closed notation
subset; anything outside it is `unparseable`. No sympy LaTeX parser or string evaluator is used (a
tripwire test forbids `sympy.parsing`, `sympify`, `parse_expr`, `eval`, ...). The accepted language,
the function-argument rule and the ambiguity table (`ADJACENCY`) are in `latex/reader.py`.
`/check` runs in a killable worker process with a time and memory limit.

### Step `reason` codes (stable; `StepResult.reason` / API `steps[].reason`, null when plainly correct)

| verdict | reason | meaning |
|---|---|---|
| unparseable | `unsupported_notation` | command/character outside the subset |
| unparseable | `ambiguous_notation` | notation we refuse to guess (`2x3`, `1\frac12`, `\frac{d}{dx} 4x`) |
| unparseable | `unknown_symbol` | letter not in the problem, `i`, `d`, or `C` outside integrals |
| unparseable | `malformed_expression` | unbalanced / truncated / not an expression |
| unparseable | `mixed_list` | a solve list mixing solved forms (`x = 2`) with other equations |
| unparseable | `empty_step` | nothing (or only a label) written |
| unparseable | `not_an_equation` | a solve step with no `=` (write `x = 2`) |
| unparseable | `too_complex` | nesting, size or number magnitude beyond limits |
| unparseable | `undefined_value` | division by zero / infinity |
| incorrect | `not_equivalent` | sampled values, or a proved nonzero difference, disagree |
| incorrect | `extra_root` | claims a solution the problem lacks  |
| incorrect | `lost_root` | an equation step lost a solution; wrong "no solution" claim |
| incorrect | `not_real` | claims a root, or contains a constant, that is not a real number |
| incorrect | `extraneous_root` | claims a value outside the problem's own real domain (check it in the original equation) |
| incorrect | `empty_domain` | antiderivative defined nowhere on the reals / nowhere the integrand is |
| inconclusive | `complex_roots_differ` | real solution sets agree but the complex ones differ (`x-1=0` for `x^3-1=0`) |
| inconclusive | `gained_roots` | an equation step gained roots (squaring, clearing denominators): valid, check candidates at the end |
| inconclusive | `domain_differs` | the sides are defined on different real domains |
| inconclusive | `unproven` | no proof, every usable sample agrees |
| inconclusive | `missing_roots` | every stated value is a root, not all roots stated yet |
| inconclusive | `contradiction` / `identity` | constant false / true statement (`1 = 0`, `0 = 0`) |
| inconclusive | `undecidable` | roots/sets could not be enumerated or compared exactly |
| inconclusive | `timeout` / `worker_failure` | verification limit hit / worker crashed |
| inconclusive | `internal_error` | verifier bug (logged) |

## Known limits

- **Solve steps are judged by solution-set equivalence over the equation's domain.** A misapplied
  law that happens to produce an equivalent equation is accepted: `\ln x + \ln 2 = \ln 4` to
  `\ln(x+2) = \ln 4` has the same real solution set (`x = 2`), so it reads `correct`. Judging the
  *rule* used is the tutor layer's job, not the verifier's.
- **Trig equations with infinite solution sets** (`\sin x = 0`) are not supported yet: such a
  problem is an `InvalidProblemError`. A planned problem-level `interval` field will restrict them
  to a finite window.
- **Some identities stay `unproven`** (`inconclusive`): when SymPy cannot prove an equality that
  every sample point agrees with (`\tan x + \cot x = \sec x \csc x`), the verdict is never rounded
  up to `correct`.
- Higher derivative labels are limited to order 8 and written with digits (`\frac{d^3 y}{dx^3}`,
  `f^{(4)}(x)`, a triple prime); a symbolic order `d^n` is unparseable.
