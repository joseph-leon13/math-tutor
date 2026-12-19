# AGENTS.md — Notebook Tutor

Instructions for any coding agent (Codex reads this file automatically).

1. **Start with `docs/CODEX-HANDOFF.md`.** It has the current state, how to verify the baseline,
   model serving, and the next task (Phase 3: ink → LaTeX).
2. **Project rules live in `CLAUDE.md`.** It's named for Claude Code, but it applies to every agent:
   layout, invariants, commands. Read it in full.
3. Decisions are in `docs/adr/`. The product spec and designs are in `docs/handoff/`.

Non-negotiables, in short:

- SymPy decides correctness; the LLM never does.
- Only `notebook_tutor.gateway` imports model SDKs.
- Inference is local only.
- Never print or commit API keys (`backend/.env`, `~/.config/tutor-serving/api.key` on the hosts).
- Ask the owner before committing or pushing.
