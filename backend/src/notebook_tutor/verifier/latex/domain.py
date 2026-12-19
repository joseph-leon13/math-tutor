"""Real-domain conditions, recorded by the reader at construction time.

SymPy simplifies while it builds: `x/x` becomes 1 and `sqrt(x)**2` becomes x, silently dropping
the points where the written expression was undefined. So the reader registers every condition
(denominator != 0, even-root radicand >= 0, log argument > 0, asin argument in [-1, 1], tan/sec:
cos != 0, cot/csc: sin != 0, symbolic powers: base > 0) BEFORE the node is built, and
`read_expression` returns the expression together with its `Domain`.

The reader is the only producer of a `Domain` (a test enforces it); everyone else may only ask
questions of one: `admits` (numeric, for sampling), `holds_exact` (for exact roots),
`restricted_set`/`emptiness` (as an interval set), and combine/rename with `and_`/`xreplace`.
"""

import random
from dataclasses import dataclass
from enum import Enum, StrEnum

import sympy
from sympy import Basic, Expr, Symbol

EVAL_DIGITS = 30
EXACT_DIGITS = 50
ZERO_TOLERANCE = 1e-12
SAMPLE_SEED = 20261219
SAMPLE_POINTS = 400
SAMPLE_RANGE = 50


def _as_expr(value: object) -> Expr:
    """Test points may be plain ints/Fractions; SymPy values pass through unchanged."""
    return value if isinstance(value, Basic) else sympy.Rational(value)


class Op(StrEnum):
    POSITIVE = "> 0"
    NONNEGATIVE = ">= 0"
    NONZERO = "!= 0"
    WITHIN_UNIT = "|.| <= 1"
    OUTSIDE_UNIT = "|.| >= 1"


class Emptiness(Enum):
    EMPTY = "empty"
    NONEMPTY = "nonempty"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class Condition:
    """`expr OP`, e.g. (x - 2) > 0. `expr` is exactly what was written, not simplified."""

    op: Op
    expr: Expr

    @property
    def is_constant(self) -> bool:
        return not self.expr.free_symbols

    def exact_at(self, point: dict[Symbol, Expr]) -> bool | None:
        """True/False when SymPy can decide the condition exactly at `point`, else None."""
        value = self.expr.xreplace({k: _as_expr(v) for k, v in point.items()})
        if value.has(sympy.zoo, sympy.nan, sympy.oo, -sympy.oo):
            return False
        if self.op is Op.NONZERO:
            zero = value.is_zero
            return None if zero is None else not zero
        if self.op in (Op.POSITIVE, Op.NONNEGATIVE):
            decided = value.is_positive if self.op is Op.POSITIVE else value.is_nonnegative
            return decided if decided is not None else self._numeric_sign(value)
        if value.is_real is False:
            return False
        size = sympy.Abs(value) - 1
        decided = size.is_nonpositive if self.op is Op.WITHIN_UNIT else size.is_nonnegative
        return decided if decided is not None else self._numeric_unit(size)

    def _numeric_sign(self, value: Expr) -> bool | None:
        try:
            number = sympy.N(value, EXACT_DIGITS)
            real, imag = number.as_real_imag()
        except (TypeError, ValueError, ArithmeticError):
            return None
        if not (real.is_Number and imag.is_Number) or abs(imag) > 1e-40:
            return False if imag.is_Number and abs(imag) > 1e-40 else None
        if abs(real) < 1e-40:
            return None
        return bool(real > 0)

    def _numeric_unit(self, size: Expr) -> bool | None:
        try:
            number = sympy.N(size, EXACT_DIGITS)
        except (TypeError, ValueError, ArithmeticError):
            return None
        if not number.is_Number or abs(number) < 1e-40:
            return None
        return bool(number <= 0) if self.op is Op.WITHIN_UNIT else bool(number >= 0)

    def holds_at(self, point: dict[Symbol, Expr]) -> bool:
        """Numeric check for sampling; anything non-real or undefined counts as NOT holding."""
        try:
            number = self.expr.evalf(EVAL_DIGITS, subs=point)
            if not number.is_number or number.has(sympy.nan, sympy.zoo, sympy.oo, -sympy.oo):
                return False
            real, imag = number.as_real_imag()
        except (TypeError, ValueError, ZeroDivisionError, ArithmeticError, AttributeError):
            return False
        if not (real.is_Number and imag.is_Number):
            return False
        if self.op is Op.NONZERO:
            return abs(real) > ZERO_TOLERANCE or abs(imag) > ZERO_TOLERANCE
        if abs(imag) > ZERO_TOLERANCE:
            return False
        return {
            Op.POSITIVE: real > 0,
            Op.NONNEGATIVE: real >= 0,
            Op.WITHIN_UNIT: abs(real) <= 1,
            Op.OUTSIDE_UNIT: abs(real) >= 1,
        }[self.op]

    def as_set(self, symbol: Symbol) -> sympy.Set | None:
        """Where the condition holds on the reals, or None when SymPy cannot say."""
        if self.is_constant:
            decided = self.exact_at({})
            if decided is None:
                return None
            return sympy.S.Reals if decided else sympy.S.EmptySet
        if self.expr.free_symbols - {symbol}:
            return None
        try:
            expr = self.expr
            if self.op is Op.POSITIVE:
                found = sympy.solveset(expr > 0, symbol, sympy.S.Reals)
            elif self.op is Op.NONNEGATIVE:
                found = sympy.solveset(expr >= 0, symbol, sympy.S.Reals)
            elif self.op is Op.NONZERO:
                zeros = sympy.solveset(expr, symbol, sympy.S.Reals)
                found = sympy.S.Reals - zeros
            elif self.op is Op.WITHIN_UNIT:
                found = sympy.solveset(sympy.Abs(expr) <= 1, symbol, sympy.S.Reals)
            else:
                found = sympy.solveset(sympy.Abs(expr) >= 1, symbol, sympy.S.Reals)
        except (ValueError, NotImplementedError, TypeError, ArithmeticError):
            return None
        if found.has(sympy.ConditionSet):
            return None
        return found

    def bad_set(self, symbol: Symbol) -> sympy.Set | None:
        """The reals where the condition FAILS (the excluded points), or None if SymPy cannot say.
        For `!= 0` this is just the zero set, which stays exact for periodic exclusions."""
        if self.expr.free_symbols - {symbol}:
            return None
        try:
            expr = self.expr
            if self.op is Op.NONZERO:
                found = sympy.solveset(expr, symbol, sympy.S.Reals)
            elif self.op is Op.POSITIVE:
                found = sympy.solveset(expr <= 0, symbol, sympy.S.Reals)
            elif self.op is Op.NONNEGATIVE:
                found = sympy.solveset(expr < 0, symbol, sympy.S.Reals)
            elif self.op is Op.WITHIN_UNIT:
                found = sympy.solveset(sympy.Abs(expr) > 1, symbol, sympy.S.Reals)
            else:
                found = sympy.solveset(sympy.Abs(expr) < 1, symbol, sympy.S.Reals)
        except (ValueError, NotImplementedError, TypeError, ArithmeticError):
            return None
        return None if found.has(sympy.ConditionSet) else found

    def xreplace(self, mapping: dict[Basic, Basic]) -> "Condition":
        return Condition(self.op, self.expr.xreplace(mapping))


@dataclass(frozen=True)
class Domain:
    """A conjunction of conditions (empty = everywhere defined)."""

    conditions: tuple[Condition, ...] = ()

    def and_(self, other: "Domain") -> "Domain":
        merged = dict.fromkeys(self.conditions + other.conditions)
        return Domain(tuple(merged))

    def xreplace(self, mapping: dict[Basic, Basic]) -> "Domain":
        return Domain(tuple(condition.xreplace(mapping) for condition in self.conditions))

    @property
    def free_symbols(self) -> set[Symbol]:
        return (
            set().union(*(c.expr.free_symbols for c in self.conditions))
            if self.conditions
            else set()
        )

    def admits(self, point: dict[Symbol, Expr]) -> bool:
        """Numeric: every condition holds at `point` (used to skip sample points)."""
        return all(condition.holds_at(point) for condition in self.conditions)

    def holds_exact(self, point: dict[Symbol, Expr]) -> bool | None:
        """Exact: True, False, or None when some condition cannot be decided."""
        outcome: bool | None = True
        for condition in self.conditions:
            decided = condition.exact_at(point)
            if decided is False:
                return False
            if decided is None:
                outcome = None
        return outcome

    def excludes(self, point: dict[Symbol, Expr]) -> bool:
        """True when a `!= 0` condition (a removed singularity) is provably violated at `point`.
        Valid for complex points too, unlike the order conditions."""
        return any(c.op is Op.NONZERO and c.exact_at(point) is False for c in self.conditions)

    def isolated_exclusions(self) -> list[tuple[Symbol, Expr]]:
        """Single points (symbol, value) removed by `!= 0` conditions in one variable
        (x = 1 for 1/(x-1)); the other conditions exclude intervals and are found by sampling."""
        found: list[tuple[Symbol, Expr]] = []
        for condition in self.conditions:
            symbols = condition.expr.free_symbols
            if condition.op is not Op.NONZERO or len(symbols) != 1:
                continue
            (symbol,) = symbols
            try:
                roots = sympy.solveset(condition.expr, symbol, sympy.S.Reals)
            except (ValueError, NotImplementedError, TypeError, ArithmeticError):
                continue
            if isinstance(roots, sympy.FiniteSet):
                found.extend((symbol, root) for root in roots)
        return found

    def single_symbol_set(self, symbol: Symbol) -> sympy.Set | None:
        """Where the conditions that mention ONLY `symbol` hold (conditions that also mention
        other symbols are ignored, which can only over-state a gap)."""
        result: sympy.Set = sympy.S.Reals
        for condition in self.conditions:
            if condition.expr.free_symbols != {symbol}:
                continue
            found = condition.as_set(symbol)
            if found is None:
                return None
            result = result.intersect(found)
        return result

    def components(self, symbol: Symbol) -> list[sympy.Set] | None:
        """The connected pieces of `single_symbol_set` (a Union of intervals splits), or None."""
        found = self.single_symbol_set(symbol)
        if found is None:
            return None
        return list(found.args) if isinstance(found, sympy.Union) else [found]

    def gap_against(self, candidate: "Domain") -> bool | None:
        """EXACT: is some real point in `self` (the reference) outside `candidate`? True/False, or
        None when SymPy cannot decide (multi-symbol conditions, unsolvable ones). Sampling is not
        used here: it never lands on removed points like cos x = 0."""
        unknown = False
        for condition in candidate.conditions:
            if condition in self.conditions:
                continue
            symbols = condition.expr.free_symbols
            if not symbols:
                if condition.exact_at({}) is False:
                    return True
                continue
            if len(symbols) != 1:
                unknown = True
                continue
            (symbol,) = symbols
            outcome = self._gap_for(condition, symbol)
            if outcome is True:
                return True
            unknown = unknown or outcome is None
        return None if unknown else False

    def _gap_for(self, condition: Condition, symbol: Symbol) -> bool | None:
        """Is some point excluded by `condition` still inside this (reference) domain? The excluded
        set is split into its parts so that finite parts (x = 1) get an exact check, periodic
        ImageSet parts (cos x = 0) are sampled, and anything else is undecided (None)."""
        reference_set, excluded = self.single_symbol_set(symbol), condition.bad_set(symbol)
        if reference_set is None or excluded is None:
            return None
        parts = list(excluded.args) if isinstance(excluded, sympy.Union) else [excluded]
        undecided = False
        for part in parts:
            common = reference_set.intersect(part)
            if common.is_empty is not None:
                if not common.is_empty:
                    return True
                continue
            if isinstance(part, sympy.FiniteSet):
                if any(self.holds_exact({symbol: point}) is not False for point in part):
                    return True
            elif isinstance(part, sympy.ImageSet):
                members = _sample_members(part)
                if any(self.holds_exact({symbol: point}) is not False for point in members):
                    return True
                undecided = undecided or not members
            else:
                undecided = True
        return None if undecided else False

    @staticmethod
    def sign_assumption(piece: sympy.Set) -> dict[str, bool]:
        """The strongest sign assumption a connected piece of the domain implies, else {}."""
        if piece.is_subset(sympy.Interval.open(0, sympy.oo)):
            return {"positive": True}
        if piece.is_subset(sympy.Interval(0, sympy.oo)):
            return {"nonnegative": True}
        if piece.is_subset(sympy.Interval.open(-sympy.oo, 0)):
            return {"negative": True}
        if piece.is_subset(sympy.Interval(-sympy.oo, 0)):
            return {"nonpositive": True}
        return {}

    def assumption_sets(self, symbol: Symbol) -> list[dict[str, bool]] | None:
        """Per connected piece of the domain, the strongest sign assumptions on `symbol` (for the
        symbolic proof): positive / nonnegative / negative / nonpositive, else {} (just real)."""
        pieces = self.components(symbol)
        if pieces is None:
            return None
        return [self.sign_assumption(p) for p in pieces if p is not sympy.S.EmptySet]

    def constant_failure(self) -> bool:
        """A symbol-free condition is false: the expression contains a non-real constant
        (`\\ln(-1)`, `\\sqrt{-4}`) or divides by a constant zero."""
        return any(c.is_constant and c.exact_at({}) is False for c in self.conditions)

    def restricted_set(self, symbol: Symbol) -> sympy.Set | None:
        """The reals where all conditions hold, or None when SymPy cannot compute it."""
        result: sympy.Set = sympy.S.Reals
        for condition in self.conditions:
            found = condition.as_set(symbol)
            if found is None:
                return None
            result = result.intersect(found)
        return result

    def emptiness(self, symbol: Symbol) -> Emptiness:
        """Is there an open set of reals where every condition holds?"""
        if self.constant_failure():
            return Emptiness.EMPTY
        found = self.restricted_set(symbol)
        if found is not None:
            if found is sympy.S.EmptySet or found.is_FiniteSet:
                return Emptiness.EMPTY
            if isinstance(found, sympy.Interval | sympy.Union):
                return Emptiness.NONEMPTY
        return Emptiness.NONEMPTY if self._sample_admits(symbol) else Emptiness.UNKNOWN

    def _sample_admits(self, symbol: Symbol) -> bool:
        generator = random.Random(SAMPLE_SEED)
        others = sorted(self.free_symbols - {symbol}, key=lambda s: s.name)
        for _ in range(SAMPLE_POINTS):
            point = {
                s: sympy.Rational(generator.randint(-SAMPLE_RANGE * 100, SAMPLE_RANGE * 100), 100)
                for s in [symbol, *others]
            }
            if self.admits(point):
                return True
        return False


# The shared 'no conditions' domain. Only this module and the reader build a Domain.
EVERYWHERE = Domain()


def _sample_members(image: sympy.ImageSet, limit: int = 3) -> list[Expr]:
    """A few concrete members of a periodic real set `{f(n) : n integer}`."""
    return [image.lamda(sympy.Integer(n)) for n in range(-limit, limit + 1)]


def domain_of(expr: Expr) -> Domain:
    """Domain of an expression OUR code derived (the reference derivative d/dx f), not parsed
    input: denominators, even roots, logs, inverse trig, tan/sec/cot/csc found in the tree. Parsed
    input always gets its domain from the reader."""
    seen: dict[Condition, None] = {}

    def add(op: Op, argument: Expr) -> None:
        condition = Condition(op, argument)
        if not (condition.is_constant and condition.exact_at({}) is True):
            seen[condition] = None

    for node in sympy.preorder_traversal(expr):
        if isinstance(node, sympy.Pow):
            base, exponent = node.args
            if exponent.is_Integer:
                if exponent < 0:
                    add(Op.NONZERO, base)
            elif exponent.is_Number:
                add(Op.POSITIVE if exponent < 0 else Op.NONNEGATIVE, base)
        elif isinstance(node, sympy.log):
            add(Op.POSITIVE, node.args[0])
        elif isinstance(node, sympy.asin | sympy.acos):
            add(Op.WITHIN_UNIT, node.args[0])
        elif isinstance(node, sympy.tan | sympy.sec):
            add(Op.NONZERO, sympy.cos(node.args[0]))
        elif isinstance(node, sympy.cot | sympy.csc):
            add(Op.NONZERO, sympy.sin(node.args[0]))
        elif isinstance(node, sympy.sign) and not _sign_is_removable(expr, node):
            add(Op.NONZERO, node.args[0])  # d|u|/dx = sign(u) u' does not exist where u = 0
    return Domain(tuple(seen))


def _sign_is_removable(expr: Expr, node: sympy.sign) -> bool:
    """x*sign(x) + |x| is fine at 0 (the sign term vanishes there), sign(x) alone is not: try the
    sign as +1 and as -1 and see whether the value at the zeros of its argument differs."""
    argument = node.args[0]
    symbols = argument.free_symbols
    if len(symbols) != 1:
        return False
    (symbol,) = symbols
    try:
        zeros = sympy.solveset(argument, symbol, sympy.S.Reals)
    except (ValueError, NotImplementedError, TypeError, ArithmeticError):
        return False
    if not isinstance(zeros, sympy.FiniteSet) or not zeros:
        return False
    plus, minus = expr.xreplace({node: sympy.Integer(1)}), expr.xreplace({node: sympy.Integer(-1)})
    return all(
        sympy.simplify(plus.xreplace({symbol: zero}) - minus.xreplace({symbol: zero})) == 0
        for zero in zeros
    )
