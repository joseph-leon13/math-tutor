"""Decide whether a candidate expression equals a reference (ADR 0003).

Order: cheap symbolic identities -> deterministic numeric spot checks (a mismatch is a
counterexample, final) -> heavier symbolic simplification -> assumption-restricted simplification.
Symbolic proof => correct; numeric mismatch => incorrect; agreement without a proof =>
inconclusive. Points where either side is complex/undefined are skipped, never counted as errors.
"""

import math
import random
from dataclasses import dataclass
from enum import Enum

import sympy
from sympy import Dummy, Expr, Rational, Symbol

from notebook_tutor.verifier.latex import EVERYWHERE, Domain, Reason
from notebook_tutor.verifier.models import Counterexample, Verdict

SAMPLE_SEED = 20261218
TARGET_VALID_POINTS = 16
MIN_CONFIDENT_POINTS = 5
MAX_CANDIDATE_POINTS = 80
RELATIVE_TOLERANCE = 1e-9
EVAL_DIGITS = 30


@dataclass(frozen=True)
class Comparison:
    """Outcome of comparing one candidate with the reference."""

    verdict: Verdict
    method: str | None = None
    detail: str = ""
    points_checked: int = 0
    counterexample: Counterexample | None = None
    reason: Reason | None = None


# Subexpressions that can turn real inputs into a non-real value. A point where ANY of them is
# non-real is outside the real domain of the expression and is skipped: otherwise
# sqrt(x)*sqrt(y) at x, y < 0 (= -sqrt(xy), a real number) would "disagree" with sqrt(xy).
_DOMAIN_NODES = (
    sympy.Pow, sympy.log, sympy.asin, sympy.acos, sympy.asec, sympy.acsc,
    sympy.acosh, sympy.atanh, sympy.acoth,
)  # fmt: skip


def _is_real_number(value: Expr) -> sympy.Expr | None:
    """The real part of a fully numeric `value`, or None when it is not (nearly) real."""
    if not value.is_number or value.has(sympy.nan, sympy.zoo, sympy.oo, -sympy.oo):
        return None
    real, imag = value.as_real_imag()
    if not (real.is_Number and imag.is_Number):
        return None
    if abs(imag) > RELATIVE_TOLERANCE * max(1, abs(real)):
        return None
    return real


def evaluate(expr: Expr, point: dict[Symbol, Rational]) -> sympy.Float | None:
    """Real value of `expr` at `point` (30 digits, no float overflow), or None when it, or any
    subexpression that could leave the reals, is complex, infinite, undefined or not numeric."""
    try:
        real = _is_real_number(expr.evalf(EVAL_DIGITS, subs=point))
        if real is None:
            return None
        for node in expr.atoms(*_DOMAIN_NODES):
            if isinstance(node, sympy.Pow) and node.exp.is_Integer:
                continue
            if node.is_real or not node.free_symbols & set(point):
                continue
            if _is_real_number(node.evalf(EVAL_DIGITS, subs=point)) is None:
                return None
    except (TypeError, ValueError, ZeroDivisionError, ArithmeticError, AttributeError):
        return None
    return real


def values_agree(left: sympy.Float, right: sympy.Float) -> bool:
    """Relative comparison with an absolute floor of 1."""
    return bool(abs(left - right) <= RELATIVE_TOLERANCE * max(1, abs(left), abs(right)))


def as_float(value: sympy.Float) -> float | None:
    """A Python float for display, or None when it does not fit (e.g. 10^400)."""
    try:
        number = float(value)
    except (OverflowError, TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def sample_points(symbols: list[Symbol], count: int = MAX_CANDIDATE_POINTS):
    """Deterministic pseudo-random rational points in [-4, 4] (never within 0.05 of zero)."""
    generator = random.Random(SAMPLE_SEED)
    ordered = sorted(symbols, key=lambda symbol: symbol.name)
    for index in range(count):
        # alternate near points (|x| <= 4, random sign) and far points (3 <= |x| <= 9, strictly
        # alternating sign), so that identities that only break beyond a shift
        # (sqrt((x+5)^2) = x+5 fails for x < -5) are caught with certainty, not by luck
        far = index % 2 == 1
        point: dict[Symbol, Rational] = {}
        for position, symbol in enumerate(ordered):
            if far:
                sign = 1 if (index // 2 + position) % 2 == 0 else -1
                numerator = sign * generator.randint(3000, 9000)
            else:
                numerator = generator.choice([-1, 1]) * generator.randint(50, 4000)
            point[symbol] = Rational(numerator, 1000)
        yield point


def _vanishes(expr: Expr) -> bool:
    """Zero, or zero everywhere it is defined (a Piecewise whose other branches are zoo/nan, as
    simplify produces for sign(x)/|x| - 1/x on the reals)."""
    if expr == 0:
        return True
    if isinstance(expr, sympy.Piecewise):
        return all(branch == 0 or branch in (sympy.zoo, sympy.nan) for branch, _ in expr.args)
    return False


def _cheap_zero(difference: Expr) -> bool:
    return difference == 0 or sympy.expand(difference) == 0 or sympy.cancel(difference) == 0


def _heavy_zero(reference: Expr, candidate: Expr, difference: Expr) -> bool:
    if _vanishes(sympy.trigsimp(difference)) or _vanishes(sympy.simplify(difference)):
        return True
    if _vanishes(sympy.simplify(sympy.expand_log(difference, force=False))):
        return True
    return reference.equals(candidate) is True


def _vanishes_under(difference: Expr, assumptions: dict[Symbol, dict[str, bool]]) -> bool:
    """Simplify with each symbol replaced by a dummy carrying its sign assumptions (always real).
    `force` in expand_log is only used when every symbol is positive, where it is valid."""
    replacements = {
        symbol: Dummy(symbol.name, real=True, **assumptions.get(symbol, {}))
        for symbol in difference.free_symbols
    }
    restricted = difference.xreplace(replacements)
    force = bool(replacements) and all(assumptions.get(s, {}).get("positive") for s in replacements)
    return _vanishes(sympy.simplify(sympy.expand_log(restricted, force=force)))


def _vanishes_on_piece(difference: Expr, symbol: Symbol, piece: sympy.Set) -> bool:
    """Prove `difference` = 0 for `symbol` in one connected piece of the domain: under the sign
    assumption the piece implies, else with the symbol shifted to its finite end (x = 1 + t, t > 0
    makes x - 1 positive, which a plain sign assumption on x cannot say)."""
    if _vanishes_under(difference, {symbol: Domain.sign_assumption(piece)}):
        return True
    if not isinstance(piece, sympy.Interval):
        return False
    for end, sign in ((piece.start, 1), (piece.end, -1)):
        if end.is_finite:
            closed = not (piece.left_open if sign == 1 else piece.right_open)
            shift = Dummy("t", real=True, nonnegative=True) if closed else Dummy("t", positive=True)
            restricted = difference.xreplace({symbol: end + sign * shift})
            if _vanishes(sympy.simplify(restricted)):
                return True
    return False


def _prove_on_domain(difference: Expr, domain: Domain) -> bool:
    """Symbolic proof under what the comparison domain implies. A union of intervals is proved
    on each connected piece."""
    symbols = sorted(difference.free_symbols, key=lambda symbol: symbol.name)
    if not symbols:
        return False
    if len(symbols) == 1:
        pieces = domain.components(symbols[0])
        if pieces is None:
            pieces = [sympy.S.Reals]
        pieces = [p for p in pieces if p is not sympy.S.EmptySet]
        return bool(pieces) and all(_vanishes_on_piece(difference, symbols[0], p) for p in pieces)
    chosen: dict[Symbol, dict[str, bool]] = {}
    for symbol in symbols:
        pieces = domain.assumption_sets(symbol)
        chosen[symbol] = pieces[0] if pieces is not None and len(pieces) == 1 else {}
    return _vanishes_under(difference, chosen)


class DomainPolicy(Enum):
    """How the two real domains may differ.

    COVER: the candidate must be defined wherever the reference is (simplify, differentiate): it
    may extend the domain (cancelling x/x) but not shrink it (ln(x^2) -> 2 ln x).
    INTERSECTION: they only have to agree where both are defined (antiderivatives, which are
    valid on an interval of the integrand's domain); the engine checks that this is non-empty."""

    COVER = "cover"
    INTERSECTION = "intersection"


def compare(
    reference: Expr,
    candidate: Expr,
    *,
    function: Expr | None = None,
    ref_domain: Domain = EVERYWHERE,
    cand_domain: Domain = EVERYWHERE,
    policy: DomainPolicy = DomainPolicy.COVER,
) -> Comparison:
    """Compare `candidate` with `reference` on the real points both domains admit. `function`,
    when given, is the function the reference differentiates (finite-difference value in a
    counterexample). A `correct` result is downgraded to `inconclusive` / domain_differs when the
    policy is COVER and some point is in the reference's domain but not the candidate's."""
    if cand_domain.constant_failure():
        # e.g. x + ln(-1): not a real number anywhere, so it can never be called equal to anything.
        verdict = Verdict.INCONCLUSIVE if ref_domain.constant_failure() else Verdict.INCORRECT
        return Comparison(
            verdict,
            detail="the step contains a constant that is not a real number",
            reason=Reason.NOT_REAL,
        )
    result = _compare_values(reference, candidate, function, ref_domain, cand_domain)
    if policy is DomainPolicy.INTERSECTION or result.verdict is Verdict.INCORRECT:
        return result
    exact = ref_domain.gap_against(cand_domain)  # exact set difference; None = SymPy can't say
    gap = exact if exact is not None else _domain_gap(reference, candidate, ref_domain, cand_domain)
    if gap and result.verdict is Verdict.INCONCLUSIVE and result.reason is Reason.UNPROVEN:
        return Comparison(
            Verdict.INCONCLUSIVE,
            method=result.method,
            detail=f"the two sides are defined on different domains; {result.detail}",
            reason=Reason.DOMAIN_DIFFERS,
            points_checked=result.points_checked,
        )
    if result.verdict is Verdict.CORRECT and (gap or exact is None):
        return Comparison(
            Verdict.INCONCLUSIVE,
            method=result.method,
            detail="the two sides are defined on different domains: equal where both are defined,"
            " but the step is undefined at points where the original is defined"
            if gap
            else "equal at every sample point, but the domains could not be compared exactly",
            reason=Reason.DOMAIN_DIFFERS if gap else Reason.UNPROVEN,
            points_checked=result.points_checked,
        )
    return result


def _domain_gap(reference: Expr, candidate: Expr, ref_domain: Domain, cand_domain: Domain) -> bool:
    """Sampling fallback for when the exact set difference is unavailable."""
    if not (ref_domain.conditions or cand_domain.conditions):
        return False
    symbols = sorted(
        reference.free_symbols | candidate.free_symbols | ref_domain.free_symbols
        | cand_domain.free_symbols,
        key=lambda symbol: symbol.name,
    )  # fmt: skip
    return any(ref_domain.admits(p) and not cand_domain.admits(p) for p in sample_points(symbols))


def _compare_values(
    reference: Expr, candidate: Expr, function: Expr | None, ref_domain: Domain, cand_domain: Domain
) -> Comparison:
    difference = candidate - reference
    if _cheap_zero(difference):
        return Comparison(
            Verdict.CORRECT, method="symbolic", detail="equal after algebraic simplification"
        )

    symbols = sorted(reference.free_symbols | candidate.free_symbols, key=lambda s: s.name)
    if difference.is_zero is False:
        # SymPy PROVES the difference is nonzero (e.g. a constant 1): exact, so tolerance-free.
        # Relative sampling alone would miss 10^400 x vs 10^400 x + 1.
        return _provably_different(reference, candidate, symbols, function)
    valid = 0
    domain_mismatches = 0
    for point in sample_points(symbols):
        if not (ref_domain.admits(point) and cand_domain.admits(point)):
            continue  # outside the written domain of either side: not a point to compare at
        expected = evaluate(reference, point)
        got = evaluate(candidate, point)
        if expected is None and got is None:
            continue
        if expected is None or got is None:
            domain_mismatches += 1
            continue
        if not values_agree(expected, got):
            return Comparison(
                Verdict.INCORRECT,
                method="numeric",
                detail="the step disagrees with the reference at a sample point",
                reason=Reason.NOT_EQUIVALENT,
                points_checked=valid + 1,
                counterexample=_counterexample(point, expected, got, function),
            )
        valid += 1
        if valid >= TARGET_VALID_POINTS:
            break

    if _heavy_zero(reference, candidate, difference):
        return Comparison(Verdict.CORRECT, method="symbolic", points_checked=valid)
    if _prove_on_domain(difference, ref_domain.and_(cand_domain)):
        return Comparison(
            Verdict.CORRECT,
            method="symbolic",
            detail="proved on the domain where both sides are defined",
            points_checked=valid,
        )
    return Comparison(
        Verdict.INCONCLUSIVE,
        method="numeric",
        detail=_inconclusive_detail(difference, valid, domain_mismatches),
        reason=Reason.DOMAIN_DIFFERS if domain_mismatches else Reason.UNPROVEN,
        points_checked=valid,
    )


def _provably_different(
    reference: Expr, candidate: Expr, symbols: list[Symbol], function: Expr | None
) -> Comparison:
    point = next(sample_points(symbols))
    expected, got = evaluate(reference, point), evaluate(candidate, point)
    found = None
    if expected is not None and got is not None:
        found = _counterexample(point, expected, got, function)
    return Comparison(
        Verdict.INCORRECT,
        method="symbolic",
        detail="the step differs from the reference by a nonzero amount",
        reason=Reason.NOT_EQUIVALENT,
        counterexample=found,
    )


def _inconclusive_detail(difference: Expr, valid: int, domain_mismatches: int) -> str:
    notes: list[str] = []
    if domain_mismatches:
        notes.append("the two sides are defined on different domains")
    if _vanishes_under(difference, {s: {"positive": True} for s in difference.free_symbols}):
        notes.append("equality was proved only for positive values, not for all real values")
    if valid < MIN_CONFIDENT_POINTS:
        notes.append(f"only {valid} usable sample point(s) were found")
    if not notes:
        notes.append("no symbolic proof; all sample points agree")
    return "; ".join(notes)


def _counterexample(
    point: dict[Symbol, Rational], expected, got, function: Expr | None
) -> Counterexample | None:
    expected_float, got_float = as_float(expected), as_float(got)
    if expected_float is None or got_float is None:
        return None  # the verdict stands; the values just do not fit a double
    finite_difference = None
    if function is not None and len(point) == 1:
        (symbol, value), *_ = point.items()
        finite_difference = central_difference(function, symbol, value)
    return Counterexample(
        point={symbol.name: float(value) for symbol, value in point.items()},
        expected=expected_float,
        got=got_float,
        finite_difference=finite_difference,
    )


def central_difference(function: Expr, symbol: Symbol, at: Rational) -> float | None:
    """(f(x+h) - f(x-h)) / 2h with h = 1e-5 (truncation and rounding error both ~1e-10)."""
    step = Rational(1, 10**5)
    upper = evaluate(function, {symbol: at + step})
    lower = evaluate(function, {symbol: at - step})
    if upper is None or lower is None:
        return None
    return as_float((upper - lower) / (2 * step))
