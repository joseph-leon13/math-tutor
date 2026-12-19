"""check_steps: per-step verdicts for a problem (ADR 0003). Pure; the sandbox bounds its runtime.

Spec decisions (kept here, next to the code):
- A step may be a chain `a = b = c`, optionally with a label. A LABEL IS A CLAIM: its derivative
  order k (`f(x)`/`y` 0, `f'(x)`/`y'`/`\\frac{dy}{dx}` 1, `f''(x)` 2) selects the k-th derivative of
  the problem's function as the reference for every side that follows. `f(x) = x^2` restates the
  function (correct), `f(x) = 2x` is incorrect, `f'(x) = 2x` is correct. Without a label the
  default is the first derivative. For simplify/equivalent/integrate only order-0 labels exist.
- Every non-label expression in the chain is compared with the reference; the worst result wins.
- Un-evaluated derivatives (`\\frac{d}{dx}(...)`, `(e^{3x})'`) in a STEP are evaluated, never
  rejected, so a product-rule step that leaves `(e^{3x})'` in place is judged by its value (it can
  be `correct`); `pending_derivative=True` tells the UI the step is not in final form.
  In a PROBLEM they are rejected: the problem field holds the bare function.
- `integrate` steps are antiderivatives: correct when d/dx(step) equals the integrand (with the
  variable declared real), so any `+ C` passes. A trailing `dx` on an integrate problem is the
  integration marker and is stripped when it matches the variable.
- `solve` is handled by `solve.py`. The notation is the closed subset of `latex/reader.py`.
"""

import logging
from collections.abc import Iterator
from dataclasses import dataclass

import sympy
from sympy import Expr, Symbol

from notebook_tutor.verifier.equivalence import Comparison, DomainPolicy, compare
from notebook_tutor.verifier.latex import (
    RESERVED_LETTERS,
    Domain,
    Emptiness,
    Kind,
    ParseFailure,
    ReadContext,
    Reason,
    Token,
    domain_of,
    real_symbol,
    tokenize,
)
from notebook_tutor.verifier.models import (
    CheckResult,
    InvalidProblemError,
    Problem,
    ProblemKind,
    StepResult,
    Verdict,
)
from notebook_tutor.verifier.parse import ParsedExpression, describe, read_claims, vocabulary
from notebook_tutor.verifier.solve import (
    SolveReference,
    build_solve_reference,
    check_solve_step,
)

logger = logging.getLogger(__name__)
_SEVERITY = {Verdict.INCORRECT: 3, Verdict.INCONCLUSIVE: 2, Verdict.CORRECT: 1}


@dataclass(frozen=True)
class Reference:
    """The problem's function `given`, and how steps are read and compared against it."""

    kind: ProblemKind
    variable: Symbol
    given: Expr
    given_domain: Domain
    context: ReadContext

    def target(self, label_order: int | None) -> Expr:
        """What a step must equal: the function itself (order 0) or its k-th derivative.
        Without a label, differentiate problems default to order 1 and all others to order 0."""
        return rewrite_sign(self.raw_target(label_order))

    def raw_target(self, label_order: int | None) -> Expr:
        """The reference exactly as SymPy differentiates it (sign(u) still there): its domain is
        computed from this, so it carries no artificial |u| != 0 from the rewrite."""
        default = 1 if self.kind is ProblemKind.DIFFERENTIATE else 0
        order = default if label_order is None else label_order
        return sympy.diff(self.given, self.variable, order) if order else self.given


def iter_check_steps(
    problem: Problem, steps_latex: list[str], start: int = 0
) -> Iterator[StepResult]:
    """Yield a StepResult per step from index `start`. Raises InvalidProblemError up front.

    Never raises for a bad step: that is an `unparseable` verdict."""
    reference = build_reference(problem)
    for index in range(start, len(steps_latex)):
        latex = steps_latex[index]
        try:
            if isinstance(reference, SolveReference):
                yield check_solve_step(index, latex, reference)
            else:
                yield _check_expression_step(index, latex, reference)
        except Exception as error:  # a verifier bug must degrade to a verdict, not a 500
            logger.exception("verifier failed on step %d", index)
            yield StepResult(
                index,
                latex,
                Verdict.INCONCLUSIVE,
                detail=f"internal verifier error ({type(error).__name__})",
                reason=Reason.INTERNAL_ERROR,
            )


def check_steps(problem: Problem, steps_latex: list[str]) -> CheckResult:
    """Check every step of a derivation (in-process; use the sandbox for untrusted input)."""
    return CheckResult(problem, tuple(iter_check_steps(problem, steps_latex)))


def verify_answer_key(problem: Problem, claimed_answer_latex: str) -> StepResult:
    """Verify a claimed final answer with exactly the same machinery as a student step."""
    return next(iter_check_steps(problem, [claimed_answer_latex]))


def build_reference(problem: Problem) -> Reference | SolveReference:
    """Parse the problem and derive the expression every step is compared with."""
    name = problem.variable
    if len(name) != 1 or not (name.isascii() and name.isalpha()) or name in RESERVED_LETTERS:
        raise InvalidProblemError(f"variable {name!r} must be one letter other than e, i, C, d")
    try:
        tokens = tokenize(problem.expression)
        if problem.kind is ProblemKind.INTEGRATE:
            tokens = _strip_integration_marker(tokens, name)
        if problem.kind is ProblemKind.SOLVE:
            return build_solve_reference(tokens, name)
        claims = read_claims(tokens, ReadContext(name))
    except ParseFailure as failure:
        raise InvalidProblemError(
            f"problem expression is not readable: {failure.detail}"
        ) from failure
    if claims.label_order not in (None, 0):
        raise InvalidProblemError("a problem is a function, not a derivative: use f(x), not f'(x)")
    given, given_domain = claims.items[-1].expr, claims.items[-1].domain
    variable = real_symbol(name)
    needs_variable = problem.kind in (ProblemKind.DIFFERENTIATE, ProblemKind.INTEGRATE)
    if needs_variable and variable not in given.free_symbols:
        raise InvalidProblemError(f"the variable {name!r} does not occur in the problem")
    context = ReadContext(
        name,
        letters=vocabulary(tokens, name) | {name},
        allow_derivatives=True,
        allow_constant=problem.kind is ProblemKind.INTEGRATE,
    )
    return Reference(problem.kind, variable, given, given_domain, context)


def _strip_integration_marker(tokens: list[Token], variable: str) -> list[Token]:
    """`x^2 \\, dx` -> `x^2`; a marker for another variable is an invalid problem."""
    if len(tokens) >= 2 and tokens[-2].kind is Kind.LETTER and tokens[-2].text == "d":
        if tokens[-1].kind is Kind.LETTER and tokens[-1].text == variable:
            return tokens[:-2]
        raise InvalidProblemError(f"the integration marker must be d{variable}")
    return tokens


def _check_expression_step(index: int, latex: str, reference: Reference) -> StepResult:
    try:
        claims = read_claims(latex, reference.context)
        if claims.label_order not in (None, 0) and reference.kind is not ProblemKind.DIFFERENTIATE:
            raise ParseFailure(
                "a derivative label (f', dy/dx, ...) only makes sense when differentiating",
                Reason.UNSUPPORTED_NOTATION,
            )
    except ParseFailure as failure:
        return StepResult(
            index, latex, Verdict.UNPARSEABLE, detail=failure.detail, reason=failure.reason
        )
    chain = claims.items
    target = reference.target(claims.label_order)
    function = reference.given if claims.label_order in (None, 1) else None  # finite difference
    integrand_label = (
        reference.kind is ProblemKind.INTEGRATE and (claims.label_letter or "F").islower()
    )
    ref_domain = _reference_domain(reference, claims.label_order)
    comparisons = [
        _compare_one(item, reference, target, function, ref_domain, as_function=integrand_label)
        for item in chain
    ]
    worst = max(comparisons, key=lambda found: _SEVERITY[found.verdict])
    parsed_srepr, parsed_latex = describe(chain[-1].expr)
    return StepResult(
        index,
        latex,
        worst.verdict,
        detail=worst.detail,
        reason=worst.reason,
        method=worst.method,
        parsed_srepr=parsed_srepr,
        parsed_latex=parsed_latex,
        pending_derivative=any(item.pending_derivative for item in chain),
        points_checked=worst.points_checked,
        counterexample=worst.counterexample,
    )


def _compare_one(
    item: ParsedExpression,
    reference: Reference,
    target: Expr,
    function: Expr | None,
    ref_domain: Domain,
    *,
    as_function: bool,
) -> Comparison:
    """`as_function`: an integrate step labelled `f(x) =` restates the integrand itself
    (an uppercase `F(x) =`, or no label, claims an antiderivative)."""
    if reference.kind is ProblemKind.INTEGRATE and not as_function:
        return _compare_antiderivative(item, reference)
    if reference.kind is not ProblemKind.DIFFERENTIATE:
        function = None
    return compare(
        target, item.expr, function=function, ref_domain=ref_domain, cand_domain=item.domain
    )


def rewrite_sign(expr: Expr) -> Expr:
    """d/dx |u| = sign(u) u'. sign(u) = u/|u| wherever u != 0 (the domain says so), and |u|^2 = u^2
    for real u: that is what lets SymPy prove d/dx ln|cos x| = -tan x and d/dx |x| = x/|x|."""
    expr = expr.replace(sympy.sign, lambda argument: argument / sympy.Abs(argument))
    return expr.replace(
        lambda node: node.is_Pow and isinstance(node.base, sympy.Abs) and node.exp.is_even,
        lambda node: node.base.args[0] ** node.exp,
    )


def _reference_domain(reference: Reference, label_order: int | None) -> Domain:
    """Where the reference value exists: the problem's own domain, plus (for derivatives) the
    domain of the derivative itself (d/dx sqrt(x) = 1/(2 sqrt(x)) excludes 0, and a step must match
    that EXACTLY, not by ignoring isolated points)."""
    if reference.kind is ProblemKind.DIFFERENTIATE:
        return reference.given_domain.and_(domain_of(reference.raw_target(label_order)))
    return reference.given_domain


def _compare_antiderivative(item: ParsedExpression, reference: Reference) -> Comparison:
    """An antiderivative F is correct iff F' = f on the intersection of both real domains AND that
    intersection contains an open interval. Symbols are real by construction, so d/dx ln|x| = 1/x is
    provable. A non-real constant (`+\\ln(-1)`) is `not_real`; an empty domain `empty_domain`."""
    candidate_domain, integrand_domain = item.domain, reference.given_domain
    variable = reference.variable
    if candidate_domain.constant_failure():
        return Comparison(
            Verdict.INCORRECT,
            detail="the antiderivative contains a constant that is not a real number",
            reason=Reason.NOT_REAL,
        )
    where = candidate_domain.and_(integrand_domain).emptiness(variable)
    if where is Emptiness.EMPTY:
        return Comparison(
            Verdict.INCORRECT,
            detail="the antiderivative is not defined on any interval where the integrand is",
            reason=Reason.EMPTY_DOMAIN,
        )
    derivative = rewrite_sign(sympy.diff(item.expr, variable))
    found = compare(
        reference.given,
        derivative,
        ref_domain=integrand_domain,
        cand_domain=candidate_domain,
        policy=DomainPolicy.INTERSECTION,
    )
    if found.verdict is Verdict.CORRECT and where is Emptiness.UNKNOWN:
        return Comparison(
            Verdict.INCONCLUSIVE,
            detail="could not confirm that the antiderivative is defined on an interval",
            reason=Reason.UNDECIDABLE,
        )
    return found
