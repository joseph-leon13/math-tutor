# ADR 0003 — SymPy decides correctness; the LLM only phrases feedback

**Status:** accepted 2026-12-18

## Context

A tutor that lets a language model judge a derivation will sometimes accept a wrong step (e.g. a
missing chain-rule factor) with confidence. For a study tool that is the worst failure: it teaches
the error.

## Decision

- `/check` is pure deterministic code: parse LaTeX → SymPy, test symbolic equivalence
  (`simplify(a - b) == 0` and friends), then confirm with numeric spot checks at several points.
  The verdict is one of `correct`, `incorrect`, `unparseable`, `inconclusive`.
- A numeric mismatch at a valid sample point is a counterexample → `incorrect` (with the point).
  Symbolic proof of equality → `correct`. If simplification cannot decide and every numeric sample
  agrees (or no sample point lies in the domain), the verdict is `inconclusive` — reported as
  such, never rounded up to `correct`.
- `/tutor` receives the verdict as input. Its system prompt forbids revealing the answer unless
  `hint_level == 3`. Its output is prose only; it cannot change the verdict.

## Consequences

The acceptance check "a wrong derivative is always flagged even if the LLM says it's fine" holds by
construction, and the verifier is unit-testable without any model running.
