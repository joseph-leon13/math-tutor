"""Value types of the verifier: problems, verdicts and per-step results (pure data, picklable)."""

from dataclasses import dataclass, field
from enum import StrEnum

from notebook_tutor.verifier.latex.errors import Reason


class ProblemKind(StrEnum):
    """What the student is asked to do; decides the reference every step is compared to."""

    DIFFERENTIATE = "differentiate"
    SIMPLIFY = "simplify"
    EQUIVALENT = "equivalent"
    SOLVE = "solve"
    INTEGRATE = "integrate"


class Verdict(StrEnum):
    """ADR 0003: the only four outcomes a step can have."""

    CORRECT = "correct"
    INCORRECT = "incorrect"
    UNPARSEABLE = "unparseable"
    INCONCLUSIVE = "inconclusive"


class InvalidProblemError(ValueError):
    """The problem itself (not a student step) cannot be parsed or has no usable reference."""


@dataclass(frozen=True)
class Problem:
    """A problem statement. `expression` is LaTeX: f for differentiate/integrate, the expression
    for simplify/equivalent, and an equation (or an expression meaning `= 0`) for solve."""

    kind: ProblemKind
    expression: str
    variable: str = "x"


@dataclass(frozen=True)
class Counterexample:
    """A point where the step and the reference disagree (feeds the UI's numeric check).

    `expected` is the reference value, `got` the step's value; `finite_difference` is the central
    difference of the problem's function at the point (differentiate problems only)."""

    point: dict[str, float]
    expected: float
    got: float
    finite_difference: float | None = None


@dataclass(frozen=True)
class StepResult:
    """Verdict for one step plus everything the UI/tutor may show about it."""

    index: int
    latex: str
    verdict: Verdict
    detail: str = ""
    reason: Reason | None = None  # stable machine-readable code (see latex/errors.py)
    method: str | None = None  # "symbolic" | "numeric" | "solveset"
    parsed_srepr: str | None = None
    parsed_latex: str | None = None
    pending_derivative: bool = False  # step still contained d/dx or a prime that we evaluated
    points_checked: int = 0
    counterexample: Counterexample | None = None


@dataclass(frozen=True)
class CheckResult:
    """All step results for one /check call, in step order."""

    problem: Problem
    steps: tuple[StepResult, ...] = field(default_factory=tuple)

    @property
    def all_correct(self) -> bool:
        """Every step correct AND in final form (a step with a pending derivative is not done)."""
        return bool(self.steps) and all(
            step.verdict is Verdict.CORRECT and not step.pending_derivative for step in self.steps
        )
