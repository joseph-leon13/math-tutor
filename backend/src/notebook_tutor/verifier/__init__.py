"""Deterministic math verifier (ADR 0003): LaTeX in, per-step verdicts out. No I/O, no models."""

from notebook_tutor.verifier.engine import check_steps, verify_answer_key
from notebook_tutor.verifier.models import (
    CheckResult,
    Counterexample,
    InvalidProblemError,
    Problem,
    ProblemKind,
    StepResult,
    Verdict,
)

__all__ = [
    "CheckResult",
    "Counterexample",
    "InvalidProblemError",
    "Problem",
    "ProblemKind",
    "StepResult",
    "Verdict",
    "check_steps",
    "verify_answer_key",
]
