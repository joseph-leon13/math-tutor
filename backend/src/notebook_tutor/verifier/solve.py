"""`solve` problems, over the REAL numbers and the equation's OWN real domain.

Every root set (the problem's and each step's) is `solveset` intersected with the domain the
reader recorded for that equation (denominators, even roots, logs ... see latex/domain.py), because
SymPy cancels `x/x` and `sqrt(x)**2` at construction and would otherwise keep excluded points.

A step is one of:
  - a solved form: `x = 2`, `x = 1, x = 2`, `x = 1 \\text{ or } x = -1`, `x = \\pm 2`, `x = 3, 7`
    (a bare value after a comma is the claim `x = 7`). Compared with the problem's restricted real
    set. A non-real value is `incorrect` (not_real); a value outside the problem's domain is
    `incorrect` (extraneous_root); listing only some roots is `inconclusive` (missing_roots).
  - an equation: `(x-1)(x-2) = 0`. Its restricted real set R_s is compared with the problem's R_p:
      R_s = R_p       -> the complex sets decide: equal `correct`, different `inconclusive`
                         (complex_roots_differ), not computable `inconclusive` (undecidable)
      R_s > R_p       -> `inconclusive` (gained_roots): squaring / clearing denominators is a
                         valid move, check the candidates in the original equation
      R_s < R_p       -> `incorrect` (lost_root);  neither -> `incorrect` (not_equivalent)
  - an explicit empty claim: `\\text{no solution}`, `\\text{no real solution}`, `\\varnothing`,
    `\\emptyset`: correct iff R_p is empty.
  - a constant statement (`1 = 0`, `0 = 0`): `inconclusive` (contradiction / identity). Inside a
    list it is `unparseable`. A bare expression with no `=` is `unparseable` (not_an_equation).
Roots match only when exactly equal: two rationals compare exactly; otherwise `simplify(a - b)`
must vanish. A numeric evaluation can only prove a difference (> 1e-40), never an equality;
undecided pairs make the step `inconclusive`. Sets, intervals, inequalities and `\\land` are
`unparseable`.
"""

from dataclasses import dataclass
from enum import Enum

import sympy
from sympy import Expr, Symbol

from notebook_tutor.verifier.equivalence import as_float, evaluate
from notebook_tutor.verifier.latex import (
    Domain,
    Kind,
    ParseFailure,
    ReadContext,
    Reason,
    Token,
    real_symbol,
)
from notebook_tutor.verifier.models import (
    Counterexample,
    InvalidProblemError,
    StepResult,
    Verdict,
)
from notebook_tutor.verifier.parse import (
    describe,
    read_pieces,
    read_side,
    split_top_level,
    vocabulary,
)

NUMERIC_DIGITS = 60
CLEARLY_NONZERO = sympy.Float("1e-40")


class Relation(Enum):
    SAME = "same"
    DIFFERENT = "different"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class Equation:
    """`left = right` with the real domain both sides were written with."""

    left: Expr
    right: Expr
    domain: Domain
    solved_value: Expr | None = None  # the claimed value when written `x = c`, `c = x`, `(x) = c`

    @property
    def residual(self) -> Expr:
        return self.left - self.right


@dataclass(frozen=True)
class SolveReference:
    """The problem: residual, domain, RESTRICTED real roots, complex roots (None when SymPy cannot
    enumerate them) and how steps are read."""

    residual: Expr
    domain: Domain
    roots: tuple[Expr, ...]
    complex_roots: tuple[Expr, ...] | None
    variable: Symbol
    context: ReadContext
    rational: bool = True  # polynomial/rational in the variable: the complex check applies


@dataclass(frozen=True)
class SetComparison:
    """Roots of one set that provably match nothing in the other, and undecided ones."""

    unmatched: list[Expr]
    undecided: bool


def build_solve_reference(tokens: list[Token], variable: str) -> SolveReference:
    """Parse the problem equation and enumerate its roots (InvalidProblemError if unusable)."""
    symbol = real_symbol(variable)
    try:
        equation = _equation(tokens, ReadContext(variable))
    except ParseFailure as failure:
        raise InvalidProblemError(
            f"problem is not an equation we can read: {failure.detail}"
        ) from failure
    residual = equation.residual
    if symbol not in residual.free_symbols and symbol not in equation.domain.free_symbols:
        raise InvalidProblemError(f"the variable {variable!r} does not occur in the problem")
    roots = restricted_roots([equation], symbol)
    if roots is None:
        raise InvalidProblemError(
            "could not enumerate the real solutions of the problem inside its domain "
            "(not a finite set SymPy can solve exactly)"
        )
    step_context = ReadContext(
        variable,
        letters=vocabulary(tokens, variable) | {variable},
        allow_derivatives=True,
        allow_pm=True,
    )
    complex_roots = _complex_roots([equation], symbol)
    return SolveReference(
        residual,
        equation.domain,
        tuple(roots),
        None if complex_roots is None else tuple(complex_roots),
        symbol,
        step_context,
        residual.is_rational_function(symbol),
    )


def check_solve_step(index: int, latex: str, reference: SolveReference) -> StepResult:
    """Verdict for one solve step against `reference`."""
    symbol = reference.variable
    try:
        pieces = read_pieces(latex, reference.context)
        if not pieces:
            return _empty_claim(index, latex, reference)
        if len(pieces) == 1 and not any(t.kind is Kind.EQUALS for t in pieces[0]):
            raise ParseFailure(f"write an equation, e.g. {symbol.name} = 2", Reason.NOT_AN_EQUATION)
        pieces = _with_bare_values_as_claims(_strip_indices(pieces, symbol), symbol)
        equations = [_equation(piece, reference.context) for piece in pieces]
        constants = [not equation.residual.free_symbols for equation in equations]
        if any(constants) and len(equations) > 1:
            raise ParseFailure("a solution list item must mention the variable", Reason.MALFORMED)
    except ParseFailure as failure:
        return StepResult(
            index, latex, Verdict.UNPARSEABLE, detail=failure.detail, reason=failure.reason
        )
    if constants[0]:
        return _constant_statement(index, latex, equations[0])

    claims = [e.solved_value is not None for e in equations]
    if any(claims) and not all(claims):
        detail = f"write each answer as {symbol.name} = ... (a list mixes answers with equations)"
        return StepResult(index, latex, Verdict.UNPARSEABLE, detail, Reason.MIXED_LIST)
    solved = all(claims)
    if solved:
        values = [e.solved_value for e in equations]
        outcome = _check_claimed_values(index, latex, values, reference)
        if outcome is not None:
            return outcome
    real_roots = restricted_roots(equations, symbol)
    if real_roots is None:
        return StepResult(
            index, latex, Verdict.INCONCLUSIVE, "could not list this step's solutions",
            Reason.UNDECIDABLE,
        )  # fmt: skip
    shown = sympy.FiniteSet(*real_roots)
    parsed_srepr, parsed_latex = describe(shown)
    base = {"parsed_srepr": parsed_srepr, "parsed_latex": parsed_latex}
    step_residual = sympy.Mul(*[e.residual for e in equations])
    extra = _unmatched(real_roots, list(reference.roots))
    missing = _unmatched(list(reference.roots), real_roots)
    if solved:
        return _judge_solved_form(index, latex, base, reference, step_residual, extra, missing)
    return _judge_equation(index, latex, base, reference, step_residual, extra, missing, equations)


def _check_claimed_values(
    index: int, latex: str, values: list[Expr], reference: SolveReference
) -> StepResult | None:
    """Solved forms: every claimed value must be real and inside the PROBLEM's domain."""
    for value in values:
        if _is_nonreal(value):
            detail = f"{sympy.latex(value)} is not a real number"
            return StepResult(index, latex, Verdict.INCORRECT, detail, Reason.NOT_REAL)
    for value in values:
        if reference.domain.holds_exact({reference.variable: value}) is False:
            detail = (
                f"{reference.variable.name} = {sympy.latex(value)} is outside the domain of the "
                "original equation (check it there)"
            )
            return StepResult(index, latex, Verdict.INCORRECT, detail, Reason.EXTRANEOUS_ROOT)
    return None


def _judge_solved_form(
    index, latex, base, reference, step_residual, extra: SetComparison, missing: SetComparison
) -> StepResult:
    if extra.unmatched:
        return _incorrect(
            index, latex, base, reference, step_residual, extra.unmatched[0], Reason.EXTRA_ROOT
        )
    if extra.undecided or missing.undecided:
        detail = "could not decide exactly whether the solutions match"
        return StepResult(index, latex, Verdict.INCONCLUSIVE, detail, Reason.UNDECIDABLE, **base)
    if missing.unmatched:
        detail = f"every value is a root; {len(missing.unmatched)} root(s) not stated yet"
        return StepResult(index, latex, Verdict.INCONCLUSIVE, detail, Reason.MISSING_ROOTS, **base)
    return StepResult(index, latex, Verdict.CORRECT, method="solveset", **base)


def _judge_equation(
    index, latex, base, reference, step_residual, extra: SetComparison, missing: SetComparison,
    equations: list[Equation],
) -> StepResult:  # fmt: skip
    certain_lost = bool(missing.unmatched) and not missing.undecided
    if len(equations) > 1 and extra.unmatched:  # a list claims all its roots: no "gained" move
        return _incorrect(
            index, latex, base, reference, step_residual, extra.unmatched[0], Reason.EXTRA_ROOT
        )
    if extra.unmatched and certain_lost:
        detail = "the step's solutions neither contain nor sit inside the problem's"
        return StepResult(
            index, latex, Verdict.INCORRECT, detail, Reason.NOT_EQUIVALENT, method="solveset",
            **base,
        )  # fmt: skip
    if certain_lost:
        return _incorrect(
            index, latex, base, reference, step_residual, missing.unmatched[0], Reason.LOST_ROOT
        )
    if extra.unmatched:
        detail = "valid move that gained roots; check the candidates against the original equation"
        return StepResult(index, latex, Verdict.INCONCLUSIVE, detail, Reason.GAINED_ROOTS, **base)
    if extra.undecided or missing.undecided or missing.unmatched:
        detail = "could not decide exactly whether the solutions match"
        return StepResult(index, latex, Verdict.INCONCLUSIVE, detail, Reason.UNDECIDABLE, **base)
    if not reference.rational or not all(
        e.residual.is_rational_function(reference.variable) for e in equations
    ):
        # Not polynomial (2^x = 16, |x| = 2, e^x = 4): SymPy's complex solution sets are not
        # meaningful, so the restricted real sets decide alone; two EMPTY sets prove nothing.
        if base["parsed_latex"] == r"\emptyset" or base["parsed_srepr"] == "EmptySet":
            detail = "both real solution sets are empty and the complex check does not apply"
            return StepResult(
                index, latex, Verdict.INCONCLUSIVE, detail, Reason.UNDECIDABLE, **base
            )
        return StepResult(index, latex, Verdict.CORRECT, method="solveset", **base)
    outcome = _complex_check(index, latex, base, equations, reference)
    if outcome is not None:
        return outcome
    return StepResult(index, latex, Verdict.CORRECT, method="solveset", **base)


def _complex_check(
    index: int, latex: str, base: dict, equations: list[Equation], reference: SolveReference
) -> StepResult | None:
    """Real sets agree. Equation steps must also have the problem's COMPLEX solution set (not
    restricted by the domain: complex relations are meaningless). None = they match."""
    step_roots = _complex_roots(equations, reference.variable)
    if step_roots is None or reference.complex_roots is None:
        detail = "could not compare the solutions over the complex numbers"
        return StepResult(index, latex, Verdict.INCONCLUSIVE, detail, Reason.UNDECIDABLE, **base)
    extra = _unmatched(step_roots, list(reference.complex_roots))
    missing = _unmatched(list(reference.complex_roots), step_roots)
    if extra.unmatched or missing.unmatched:
        # The real sets already agree, so the step is valid over the reals; it just is not
        # algebraically equivalent (x - 1 = 0 for x^3 - 1 = 0). Never correct, never incorrect.
        detail = "the real solutions match, but the solutions over the complex numbers differ"
        return StepResult(
            index, latex, Verdict.INCONCLUSIVE, detail, Reason.COMPLEX_ROOTS_DIFFER, **base
        )
    if extra.undecided or missing.undecided:
        detail = "could not decide exactly whether the complex solutions match"
        return StepResult(index, latex, Verdict.INCONCLUSIVE, detail, Reason.UNDECIDABLE, **base)
    return None


def _empty_claim(index: int, latex: str, reference: SolveReference) -> StepResult:
    base = {"parsed_srepr": "EmptySet", "parsed_latex": r"\emptyset"}
    if not reference.roots:
        return StepResult(index, latex, Verdict.CORRECT, method="solveset", **base)
    detail = "the problem has real solutions"
    return StepResult(
        index, latex, Verdict.INCORRECT, detail, Reason.LOST_ROOT, method="solveset", **base
    )


def _constant_statement(index: int, latex: str, equation: Equation) -> StepResult:
    """`1 = 0` / `0 = 0`: no variable, so nothing is said about the solutions."""
    residual = equation.residual
    if residual == 0 or sympy.simplify(residual) == 0:
        detail = "this is always true and says nothing about the solutions"
        return StepResult(index, latex, Verdict.INCONCLUSIVE, detail, Reason.IDENTITY)
    detail = "this is never true and says nothing about the variable"
    return StepResult(index, latex, Verdict.INCONCLUSIVE, detail, Reason.CONTRADICTION)


def root_relation(first: Expr, second: Expr) -> Relation:
    """Exact comparison of two roots. Rationals compare exactly; otherwise `simplify(a - b)` must
    vanish for SAME. Numeric evaluation can only show a difference, never equality."""
    if not (first.is_finite and second.is_finite):
        return Relation.UNKNOWN
    if first.is_Rational and second.is_Rational:
        return Relation.SAME if first == second else Relation.DIFFERENT
    difference = first - second
    if difference == 0 or sympy.simplify(difference) == 0:
        return Relation.SAME
    try:
        clearly_nonzero = abs(sympy.N(difference, NUMERIC_DIGITS)) > CLEARLY_NONZERO
    except (TypeError, ValueError, ArithmeticError):
        return Relation.UNKNOWN
    return Relation.DIFFERENT if clearly_nonzero else Relation.UNKNOWN


def _unmatched(source: list[Expr], other: list[Expr]) -> SetComparison:
    """Roots of `source` that provably match nothing in `other`, and whether any are undecided."""
    unmatched: list[Expr] = []
    undecided = False
    for root in source:
        relations = [root_relation(root, candidate) for candidate in other]
        if Relation.SAME in relations:
            continue
        if Relation.UNKNOWN in relations:
            undecided = True
        else:
            unmatched.append(root)
    return SetComparison(unmatched, undecided)


def _is_nonreal(value: Expr) -> bool:
    """True when `value` is a non-real number (sqrt(-3), ln(-1), (-8)^(1/3), 7*sqrt(-1))."""
    if value.is_real:
        return False
    if value.is_real is False:
        return True
    try:
        return abs(sympy.im(sympy.N(value, NUMERIC_DIGITS))) > CLEARLY_NONZERO
    except (TypeError, ValueError, ArithmeticError):
        return False


def _incorrect(
    index: int, latex: str, base: dict, reference: SolveReference, step_residual: Expr,
    witness: Expr, reason: Reason,
) -> StepResult:  # fmt: skip
    point = {reference.variable: witness}
    expected = evaluate(reference.residual, point)
    got = evaluate(step_residual, point)
    counterexample = None
    position = as_float(witness)
    if expected is not None and got is not None and position is not None:
        expected_float, got_float = as_float(expected), as_float(got)
        if expected_float is not None and got_float is not None:
            counterexample = Counterexample(
                {reference.variable.name: position}, expected_float, got_float
            )
    why = "extra root" if reason is Reason.EXTRA_ROOT else "lost a root"
    return StepResult(
        index,
        latex,
        Verdict.INCORRECT,
        detail=f"the step's solutions differ from the problem's ({why})",
        reason=reason,
        method="solveset",
        counterexample=counterexample,
        **base,
    )


def _strip_indices(pieces: list[list[Token]], symbol: Symbol) -> list[list[Token]]:
    """`x_1 = 2, x_2 = -2`: in a list, an indexed variable on the left of `=` is just `x`."""
    if len(pieces) < 2:
        return pieces
    cleaned = []
    for piece in pieces:
        kinds = [t.kind for t in piece]
        braced = kinds[:6] == [Kind.LETTER, Kind.UNDERSCORE, Kind.LBRACE, Kind.NUM, Kind.RBRACE,
                               Kind.EQUALS]  # fmt: skip
        plain = kinds[:4] == [Kind.LETTER, Kind.UNDERSCORE, Kind.NUM, Kind.EQUALS]
        if piece[0].text == symbol.name and (braced or plain):
            piece = [piece[0], *piece[5 if braced else 3 :]]
        cleaned.append(piece)
    return cleaned


def _with_bare_values_as_claims(pieces: list[list[Token]], symbol: Symbol) -> list[list[Token]]:
    """In a list, a piece without `=` is a claimed value: `x = 3, 7` means `x = 3, x = 7`."""
    if len(pieces) == 1:
        return pieces
    claim = [Token(Kind.LETTER, symbol.name), Token(Kind.EQUALS, "=")]
    return [p if any(t.kind is Kind.EQUALS for t in p) else claim + p for p in pieces]


def _equation(piece: list[Token], context: ReadContext) -> Equation:
    """`left = right` (a lone expression means `expression = 0`), with both sides' domains."""
    sides = split_top_level(piece, Kind.EQUALS)
    if len(sides) == 1:
        read = read_side(sides[0], context)
        return Equation(read.expr, sympy.Integer(0), read.domain)
    if len(sides) != 2 or not all(sides):
        raise ParseFailure(
            "a solve step needs exactly one '=' with both sides filled in", Reason.MALFORMED
        )
    left, right = read_side(sides[0], context), read_side(sides[1], context)
    variable = real_symbol(context.variable)
    value: Expr | None = None
    if _is_plain_variable(sides[0], context.variable) and variable not in right.expr.free_symbols:
        value = right.expr
    elif _is_plain_variable(sides[1], context.variable) and variable not in left.expr.free_symbols:
        value = left.expr
    return Equation(left.expr, right.expr, left.domain.and_(right.domain), value)


def _is_plain_variable(tokens: list[Token], name: str) -> bool:
    """Written exactly `x` or `(x)` (SymPy may simplify x^2/x to x, which would not be a solved
    form as written)."""
    inner = tokens
    if len(tokens) == 3 and tokens[0].kind in (Kind.LPAREN, Kind.LBRACKET):
        inner = tokens[1:2]
    return len(inner) == 1 and inner[0].kind is Kind.LETTER and inner[0].text == name


def restricted_roots(equations: list[Equation], symbol: Symbol) -> list[Expr] | None:
    """Real roots of the equations (a union) INSIDE each equation's own domain, or None when
    SymPy cannot enumerate them or a root's membership cannot be decided exactly."""
    roots: list[Expr] = []
    for equation in equations:
        found = _restricted(equation, symbol)
        if found is None:
            return None
        roots.extend(found)
    return roots


def _restricted(equation: Equation, symbol: Symbol) -> list[Expr] | None:
    allowed = equation.domain.restricted_set(symbol)
    candidates = None
    if allowed is not None:
        candidates = _roots(equation.residual, symbol, sympy.S.Reals.intersect(allowed))
    if candidates is None:
        candidates = _roots(equation.residual, symbol, sympy.S.Reals)
    if candidates is None:
        candidates = _roots_after_combining_logs(equation.residual, symbol)
    if candidates is None:
        return None
    kept: list[Expr] = []
    for root in candidates:
        decided = equation.domain.holds_exact({symbol: root})
        if decided is None:
            return None
        if decided:
            kept.append(root)
    return kept


def _complex_roots(equations: list[Equation], symbol: Symbol) -> list[Expr] | None:
    """Complex roots of the equations, minus removed singularities (`!= 0` conditions)."""
    roots: list[Expr] = []
    for equation in equations:
        found = _roots(equation.residual, symbol, sympy.S.Complexes)
        if found is None:
            return None
        roots.extend(r for r in found if not equation.domain.excludes({symbol: r}))
    return roots


def _roots_after_combining_logs(residual: Expr, symbol: Symbol) -> list[Expr] | None:
    """log x + log(x-3) = 1: SymPy cannot solve the sum, but can solve log(x(x-3)/10) = 0. Combining
    logs assumes their arguments are positive, which is exactly the domain the caller then
    enforces on every root, so no spurious root survives."""
    if not residual.has(sympy.log):
        return None
    numerator, denominator = sympy.fraction(sympy.together(residual))
    if denominator.has(symbol):
        return None
    return _roots(sympy.logcombine(numerator, force=True), symbol, sympy.S.Reals)


def _roots(residual: Expr, symbol: Symbol, domain: sympy.Set) -> list[Expr] | None:
    """Roots of `residual = 0` in `domain`, or None when they cannot be enumerated."""
    if residual.free_symbols - {symbol}:
        return None
    try:
        solutions = sympy.solveset(residual, symbol, domain=domain)
    except (ValueError, NotImplementedError, TypeError):
        return None  # e.g. "Absolute values cannot be inverted in the complex domain"
    if solutions is sympy.S.EmptySet:
        return []
    if isinstance(solutions, sympy.FiniteSet):
        return list(solutions)
    return None  # Interval / ImageSet / ConditionSet: not a finite list
