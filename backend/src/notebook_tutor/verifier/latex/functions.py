"""Meaning of the whitelisted function commands (decisions 1 and 4 of the reader spec)."""

import sympy
from sympy import Expr

from notebook_tutor.verifier.latex.domain import Op
from notebook_tutor.verifier.latex.errors import ParseFailure, Reason

_PLAIN = {
    "sin": sympy.sin, "cos": sympy.cos, "tan": sympy.tan,
    "cot": sympy.cot, "sec": sympy.sec, "csc": sympy.csc,
    "arcsin": sympy.asin, "arccos": sympy.acos, "arctan": sympy.atan,
    "sinh": sympy.sinh, "cosh": sympy.cosh, "tanh": sympy.tanh,
    "exp": sympy.exp,
}  # fmt: skip
# `\sin^{-1}` is the inverse function (not 1/sin) for exactly these six.
_INVERSES = {
    "sin": sympy.asin, "cos": sympy.acos, "tan": sympy.atan,
    "cot": sympy.acot, "sec": sympy.asec, "csc": sympy.acsc,
}  # fmt: skip


def apply_function(name: str, argument: Expr, base: Expr | None) -> Expr:
    """`\\ln` is natural. `\\log` is base 10; `\\log_b` is log(x)/log(b), so differentiation sees
    the base. A base is only legal on `\\log`."""
    if name == "ln":
        _no_base(name, base)
        return sympy.log(argument)
    if name == "log":
        return sympy.log(argument) / sympy.log(10 if base is None else base)
    _no_base(name, base)
    return _PLAIN[name](argument)


def inverse_function(name: str, argument: Expr) -> Expr:
    """`\\sin^{-1} x` -> asin(x). Other functions have no unambiguous `^{-1}` reading."""
    if name not in _INVERSES:
        raise ParseFailure(
            f"\\{name}^{{-1}} is ambiguous; write 1/\\{name} or an explicit inverse",
            Reason.AMBIGUOUS_NOTATION,
        )
    return _INVERSES[name](argument)


def _no_base(name: str, base: Expr | None) -> None:
    if base is not None:
        raise ParseFailure(f"\\{name} cannot take a subscript base", Reason.UNSUPPORTED_NOTATION)


def function_conditions(
    name: str, argument: Expr, base: Expr | None, inverse: bool
) -> list[tuple[Op, Expr]]:
    """Real-domain conditions of `name(argument)` (registered by the reader before building)."""
    if name == "ln":
        return [(Op.POSITIVE, argument)]
    if name == "log":
        found = [(Op.POSITIVE, argument)]
        if base is not None:
            found += [(Op.POSITIVE, base), (Op.NONZERO, base - 1)]
        return found
    if inverse:
        if name in ("sin", "cos"):
            return [(Op.WITHIN_UNIT, argument)]
        if name in ("sec", "csc"):
            return [(Op.OUTSIDE_UNIT, argument)]
        return []
    if name in ("arcsin", "arccos"):
        return [(Op.WITHIN_UNIT, argument)]
    if name in ("tan", "sec"):
        return [(Op.NONZERO, sympy.cos(argument))]
    if name in ("cot", "csc"):
        return [(Op.NONZERO, sympy.sin(argument))]
    return []
