# ADR 0002 — Model calls go through an in-process router, not a LiteLLM Gateway

**Status:** accepted 2026-12-18

## Context

`rag-harness-service` (ADR 0002 there) routes every model call through a LiteLLM Gateway container
by alias. This app needs router state as a first-class UX signal: a compute pill
("Spark · 42 ms" / "Desktop 5070 · Spark offline"), 5 s health checks, an "away for repair" flag,
user-ordered backends, and "return to the Spark only after the current problem". LiteLLM's
fallbacks hide which backend answered and need their own Postgres.

## Decision

Keep the *rule* from rag-harness ADR 0002 — one model seam — but implement it in-process:

- `notebook_tutor.gateway` is the only package allowed to import `openai` (or any model SDK).
  import-linter enforces this.
- `notebook_tutor.router` holds the ordered backend list, health state, and the selection policy as
  deterministic code. It exposes the active backend + latency for `/api/v1/health` and the pill.
- Callers ask for a role (`tutor`, `ocr`), never a host or model name.

## Consequences

- No extra containers; router state is readable directly.
- A later cloud provider slots in as one more backend entry behind the same seam.
