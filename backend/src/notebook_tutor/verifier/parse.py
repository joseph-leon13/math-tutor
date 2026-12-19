"""Text -> SymPy for steps and problems, on top of the strict reader in `latex/`.

This module owns the statement-level structure the reader does not know about: `=` chains and
labels, and solve lists (`x = 1, x = 2`, `\\text{or}`, `\\pm`, `\\text{no solution}`).

A label is a CLAIM, not decoration: `f(x)`/`y` is order 0, `f'(x)`/`y'`/`\\frac{dy}{dx}`/
`\\frac{d}{dx}` order 1, `f''(x)` order 2, and the engine checks the right-hand sides against
that derivative of the problem's function. Pending derivatives in a student step are evaluated and
flagged; problem statements may not contain any.
"""

import re
from dataclasses import dataclass

import sympy
from sympy import Expr

from notebook_tutor.verifier.latex import (
    EVERYWHERE,
    RESERVED_LETTERS,
    Domain,
    Kind,
    ParseFailure,
    Read,
    ReadContext,
    Reason,
    Token,
    read_expression,
    tokenize,
)

MAX_EXPRESSION_OPS = 400
_LABEL_LETTERS = frozenset("fghyFGH")
_OPENERS = {Kind.LPAREN, Kind.LBRACKET, Kind.LBRACE}
_CLOSERS = {Kind.RPAREN, Kind.RBRACKET, Kind.RBRACE}


@dataclass(frozen=True)
class ParsedExpression:
    """A SymPy expression plus whether we had to evaluate a pending derivative."""

    expr: Expr
    pending_derivative: bool = False
    domain: Domain = EVERYWHERE


@dataclass(frozen=True)
class Claims:
    """The expressions a step asserts, and the derivative order its label promised (None = no
    label; the engine then uses the problem's default)."""

    items: list[ParsedExpression]
    label_order: int | None = None
    label_letter: str | None = None  # `f` (the function itself) vs `F` (an antiderivative)


def split_top_level(tokens: list[Token], *kinds: Kind) -> list[list[Token]]:
    """Split on the given token kinds outside any ( ) [ ] { } group."""
    parts: list[list[Token]] = [[]]
    depth = 0
    for token in tokens:
        depth += token.kind in _OPENERS
        depth = max(0, depth - (token.kind in _CLOSERS))
        if depth == 0 and token.kind in kinds:
            parts.append([])
        else:
            parts[-1].append(token)
    return parts


def vocabulary(tokens: list[Token], variable: str) -> frozenset[str]:
    """Letters a problem statement uses, label excluded: the vocabulary of its steps."""
    sides = split_top_level(tokens, Kind.EQUALS)
    probe = ReadContext(variable)
    if len(sides) > 1 and sides[0] and _label_order(sides[0], probe) is not None:
        sides = sides[1:]
    return frozenset(
        token.text
        for side in sides
        for token in side
        if token.kind is Kind.LETTER and token.text != "e"
    )


def read_claims(text: str | list[Token], context: ReadContext) -> Claims:
    """Parse `[label =] a [= b ...]`. The label (see module docstring) is parsed, not dropped;
    an empty first side (`= expr`) is ignored. Every remaining side must read in full."""
    tokens = tokenize(text) if isinstance(text, str) else text
    sides = split_top_level(tokens, Kind.EQUALS)
    order: int | None = None
    letter: str | None = None
    if len(sides) > 1 and len(sides[0]) == 1 and sides[0][0].text in RESERVED_LETTERS:
        raise ParseFailure(
            "e, i, C and d have fixed meanings and cannot label a step",
            Reason.UNSUPPORTED_NOTATION,
        )
    if len(sides) > 1 and not sides[0]:
        sides = sides[1:]
    elif len(sides) > 1:
        order = _label_order(sides[0], context)
        if order is not None:
            letter = sides[0][0].text if sides[0][0].kind is Kind.LETTER else None
            sides = sides[1:]
    if len(sides) == 1 and not sides[0]:
        raise ParseFailure("empty step", Reason.EMPTY_STEP)
    if any(not side for side in sides):
        raise ParseFailure("empty side of '='", Reason.MALFORMED)
    return Claims([read_side(side, context) for side in sides], order, letter)


def read_side(tokens: list[Token], context: ReadContext) -> ParsedExpression:
    """Read one side as an expression and finish it (evaluate derivatives, sanity checks)."""
    try:
        return _finish(read_expression(tokens, context))
    except RecursionError as error:
        raise ParseFailure("expression is nested too deeply", Reason.TOO_COMPLEX) from error


def read_pieces(text: str, context: ReadContext) -> list[list[Token]]:
    """Solve lists: split on top-level `,` / `\\text{or}`; expand one `\\pm` per piece.

    A step that is exactly `\\text{no solution}` / `\\varnothing` returns [] (the empty claim)."""
    tokens = tokenize(text)
    if len(tokens) == 1 and tokens[0].kind is Kind.EMPTY_SET:
        return []
    pieces: list[list[Token]] = []
    for piece in split_top_level(tokens, Kind.COMMA, Kind.OR):
        if not piece:
            raise ParseFailure("empty item in a list of solutions", Reason.MALFORMED)
        signs = [i for i, token in enumerate(piece) if token.kind is Kind.PM]
        if len(signs) > 1:
            raise ParseFailure(
                "only one \\pm per solution is supported", Reason.UNSUPPORTED_NOTATION
            )
        if not signs:
            pieces.append(piece)
        elif not context.allow_pm:
            raise ParseFailure("\\pm is only allowed when solving", Reason.UNSUPPORTED_NOTATION)
        else:
            at = signs[0]
            for kind, sign in ((Kind.PLUS, "+"), (Kind.MINUS, "-")):
                pieces.append(piece[:at] + [Token(kind, sign)] + piece[at + 1 :])
    return pieces


MAX_LABEL_ORDER = 8
# \frac{d^n y}{dx^n}, \frac{d^n}{dx^n}, \frac{dy}{dx}, \frac{d}{dx} (n digits), flattened text
_LEIBNIZ = r"\{d(?:\^\{?(\d+)\}?)?([a-zA-Z]?)\}\{d{variable}(?:\^\{?(\d+)\}?)?\}"


def _label_order(side: list[Token], context: ReadContext) -> int | None:
    """Derivative order of a label side, else None.

    `f`/`y` 0, `f'(x)` 1, a triple prime 3, `f^{(4)}(x)` 4, `\\frac{dy}{dx}` 1,
    `\\frac{d^2y}{dx^2}` 2, `\\frac{d^n}{dx^n}` n (digits). A letter that belongs to the problem
    is never a label; `\\frac{dx}{dx}` is rejected."""
    kinds = [token.kind for token in side]
    taken = (context.letters or frozenset()) | {context.variable}
    if kinds[0] is Kind.LETTER and side[0].text in _LABEL_LETTERS - taken:
        rest, order = kinds[1:], 0
        if rest[:6] == [Kind.CARET, Kind.LBRACE, Kind.LPAREN, Kind.NUM, Kind.RPAREN, Kind.RBRACE]:
            order = int(side[4].text)  # f^{(n)}
            rest = rest[6:]
        while rest[:1] == [Kind.PRIME]:
            rest = rest[1:]
            order += 1
        if order > MAX_LABEL_ORDER:
            raise ParseFailure("derivative order too high", Reason.TOO_COMPLEX)
        if not rest:
            return order
        if rest == [Kind.LPAREN, Kind.LETTER, Kind.RPAREN] and side[-2].text == context.variable:
            return order
        return None
    if kinds[0] is Kind.FRAC:
        inner = "".join(token.text for token in side[1:])
        match = re.fullmatch(_LEIBNIZ.replace("{variable}", re.escape(context.variable)), inner)
        if match is None:
            return None
        top, dependent, bottom = match[1], match[2], match[3]
        if top != bottom:
            raise ParseFailure("d^n / dx^m needs the same n above and below", Reason.MALFORMED)
        if dependent == context.variable:
            raise ParseFailure("dx/dx is not a function label", Reason.UNSUPPORTED_NOTATION)
        order = int(top) if top else 1
        if not 1 <= order <= MAX_LABEL_ORDER:
            raise ParseFailure("derivative order out of range", Reason.TOO_COMPLEX)
        return order
    return None


def _finish(read: Read) -> ParsedExpression:
    raw = read.expr
    if sympy.count_ops(raw) > MAX_EXPRESSION_OPS:
        raise ParseFailure("expression is too large to check", Reason.TOO_COMPLEX)
    pending = raw.has(sympy.Derivative)
    expr = raw.doit() if pending else raw
    if expr.has(sympy.zoo, sympy.nan, sympy.oo, -sympy.oo):
        raise ParseFailure("expression is undefined or infinite", Reason.UNDEFINED_VALUE)
    return ParsedExpression(expr, pending_derivative=pending, domain=read.domain)


def describe(expr: Expr) -> tuple[str | None, str | None]:
    """(srepr, latex) of `expr` for the UI, or Nones when SymPy cannot print it (a 5000-digit
    integer exceeds Python's int-to-str limit); describing must never fail a verdict."""
    try:
        return sympy.srepr(expr)[:2000], sympy.latex(expr)[:2000]
    except (ValueError, RecursionError):
        return None, None
