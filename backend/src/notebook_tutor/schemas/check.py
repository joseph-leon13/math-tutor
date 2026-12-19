"""Request/response bodies for POST /api/v1/check."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

from notebook_tutor.verifier import CheckResult, Counterexample, ProblemKind, StepResult, Verdict
from notebook_tutor.verifier.latex import MAX_LATEX_LENGTH, RESERVED_LETTERS, Reason

MAX_STEPS = 30
Latex = Annotated[str, StringConstraints(max_length=MAX_LATEX_LENGTH)]


class ProblemIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: ProblemKind
    expression: Annotated[str, StringConstraints(min_length=1, max_length=MAX_LATEX_LENGTH)]
    variable: Annotated[str, StringConstraints(pattern=r"^[A-Za-z]$")] = "x"

    @field_validator("variable")
    @classmethod
    def _variable_is_not_reserved(cls, value: str) -> str:
        if value in RESERVED_LETTERS:
            raise ValueError("variable cannot be e, i, C or d (they have a fixed meaning)")
        return value


class CheckRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    problem: ProblemIn
    steps_latex: Annotated[list[Latex], Field(min_length=1, max_length=MAX_STEPS)]


class CounterexampleOut(BaseModel):
    point: dict[str, float]
    expected: float
    got: float
    finite_difference: float | None

    @classmethod
    def from_domain(cls, found: Counterexample) -> "CounterexampleOut":
        return cls(**found.__dict__)


class StepOut(BaseModel):
    index: int
    latex: str
    verdict: Verdict
    detail: str
    reason: Reason | None
    method: str | None
    parsed_srepr: str | None
    parsed_latex: str | None
    pending_derivative: bool
    points_checked: int
    counterexample: CounterexampleOut | None

    @classmethod
    def from_domain(cls, step: StepResult) -> "StepOut":
        found = step.counterexample
        return cls(
            index=step.index,
            latex=step.latex,
            verdict=step.verdict,
            detail=step.detail,
            reason=step.reason,
            method=step.method,
            parsed_srepr=step.parsed_srepr,
            parsed_latex=step.parsed_latex,
            pending_derivative=step.pending_derivative,
            points_checked=step.points_checked,
            counterexample=None if found is None else CounterexampleOut.from_domain(found),
        )


class CheckResponse(BaseModel):
    steps: list[StepOut]
    all_correct: bool

    @classmethod
    def from_domain(cls, result: CheckResult) -> "CheckResponse":
        return cls(
            steps=[StepOut.from_domain(step) for step in result.steps],
            all_correct=result.all_correct,
        )
