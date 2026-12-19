"""Closed polynomial and exponential answer languages for fixed calculus exercises."""

import re

from sympy import ImmutableMatrix, Poly, diff, hessian, integrate

from notebook_tutor.verifier.latex import (
    Kind,
    ParseFailure,
    ReadContext,
    read_expression,
    real_symbol,
    tokenize,
)

X, Y = real_symbol("x"), real_symbol("y")
_ALLOWED = {
    Kind.NUM,
    Kind.LETTER,
    Kind.PLUS,
    Kind.MINUS,
    Kind.TIMES,
    Kind.LPAREN,
    Kind.RPAREN,
    Kind.CARET,
    Kind.LBRACE,
    Kind.RBRACE,
}
_POWER = re.compile(r"[1-6]")


def polynomial(text: str, *, univariate: bool = False):
    """Limit size before constructing expressions. No division or powered groups."""
    try:
        tokens = tokenize(text)
        variables = {"x"} if univariate else {"x", "y"}
        if not tokens or len(tokens) > 32:
            raise ValueError("Write a polynomial with at most 32 tokens per entry.")
        for i, t in enumerate(tokens):
            if t.kind not in _ALLOWED or (t.kind == Kind.LETTER and t.text not in variables):
                raise ValueError(
                    "Only polynomial expressions in the indicated variables are supported."
                )
            if t.kind == Kind.NUM and len(t.text) > 9:
                raise ValueError("Use coefficients of at most nine digits.")
            if t.kind == Kind.CARET:
                after = tokens[i + 1 :]
                if after and after[0].kind == Kind.LBRACE:
                    if len(after) < 3 or after[2].kind != Kind.RBRACE:
                        raise ValueError("Use a single positive integer power.")
                    after = after[1:]
                if (
                    not i
                    or tokens[i - 1].kind != Kind.LETTER
                    or not after
                    or not _POWER.fullmatch(after[0].text)
                ):
                    raise ValueError("Only variables can carry powers from 1 to 6.")
        return read_expression(tokens, ReadContext("x", frozenset(variables))).expr
    except ParseFailure as exc:
        raise ValueError(exc.detail) from exc


def check_field(name: str, cells: list[list[str]]) -> bool:
    f = X**2 * Y + 3 * X * Y**2
    match name:
        case "gradient":
            key = ImmutableMatrix([[diff(f, X), diff(f, Y)]])
        case "hessian":
            key = hessian(f, (X, Y))
        case "jacobian":
            key = ImmutableMatrix([X**2 + Y, X * Y]).jacobian([X, Y])
        case _:
            raise ValueError("Unknown field exercise.")
    values = [[polynomial(value) for value in row] for row in cells]
    return all(
        Poly(value - key[i, j], X, Y).is_zero
        for i, row in enumerate(values)
        for j, value in enumerate(row)
    )


def triangular_integral():
    return integrate(X + Y, (Y, 0, X), (X, 0, 1))


_EXPONENTIAL = re.compile(
    r"(?P<scale>[+-]?[0-9]{1,5}|[+-]?)\s*(?:e\s*\^\s*\{(?P<exponent>[^{}]+)\}"
    r"|\\exp\s*\((?P<argument>[^()]+)\))"
)


def check_ode(name: str, text: str) -> bool:
    value = re.sub(r"^y(?:\s*\(\s*x\s*\))?\s*=\s*", "", text)
    if name == "acceleration":
        y = polynomial(value, univariate=True)
        return bool(
            Poly(diff(y, X, 2) - 6 * X, X).is_zero
            and y.subs(X, 0) == 4
            and diff(y, X).subs(X, 0) == 2
        )
    if name != "growth":
        raise ValueError("Unknown differential equation.")
    match = _EXPONENTIAL.fullmatch(value)
    if not match:
        raise ValueError(r"Write a constant times an exponential, for example 5e^{2x}.")
    factor = match["scale"]
    scale = int(factor + "1" if factor in {"", "+", "-"} else factor)
    exponent = polynomial(match["exponent"] or match["argument"], univariate=True)
    # Division by exp(exponent) is safe on the reals. Avoid exponential
    # evaluation entirely when the exponent at zero is nonzero.
    return bool(exponent.subs(X, 0) == 0 and scale == 2 and Poly(diff(exponent, X) - 3, X).is_zero)
