# ADR 0004 — Free-text answers are graded by rubric extraction, code cells run in the browser

**Status:** accepted 2026-12-18

## Context

The seminar loop (`docs/design/CURRICULUM.md`) adds answers SymPy cannot grade: one-sentence
claims, oral-defense answers, paper deconstructions, and code experiments. A common design lets an
LLM "grade against a rubric", which puts a model's judgment directly on mastery and unlocks —
violating ADR 0003's rule that the model never decides correctness.

## Decision

1. **Free text → rubric booleans → code.** Each question ships with explicit rubric points. The LLM's
   only job is perception: return a schema-validated object `{point_id: covered (bool), evidence
   (quote)}`. A deterministic scorer turns that into a score; free-text scores carry lower mastery
   weight than SymPy-verified work; the user can override any point.
2. **Paper drills are self-assessed.** The user compares their answer to the revealed paper answer;
   LLM feedback is advisory and awards no mastery by itself.
3. **Code cells run in-browser via Pyodide** (NumPy/SciPy) on the laptop. Experiments are graded
   by assertions shipped with the node. No server-side execution of user code.
4. **No cloud fallback** for any of this (ADR 0002; local-only compute).

## Consequences

- Mastery, unlocks and scheduling stay fully deterministic and testable.
- Rubric quality becomes content work: each defense question needs well-chosen points.
- Pyodide adds a sizable lazy-loaded bundle to the client (loaded only when a code cell opens).
