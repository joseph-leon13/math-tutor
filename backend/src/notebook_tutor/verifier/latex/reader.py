"""Strict recursive-descent reader: tokens -> SymPy expression, for a closed notation subset.

Nothing here delegates to a third-party LaTeX parser, so every construct has exactly the meaning
written down below; anything else is a ParseFailure (-> verdict `unparseable`).

Language
  literals    integers and decimals (exact Rational); letters; `\\pi` (or the pi sign); `e` = Euler
  operators   + - \\cdot \\times * \\div /   unary +/- at the start of a term
  grouping    ( ) [ ]  (also \\left \\right and \\big.. variants), |x| = abs
  frac/root   \\frac \\dfrac \\tfrac, \\sqrt{..}, \\sqrt[n]{..}; the sqrt sign takes one token
  scripts     ^ and _ ; unbraced = exactly ONE token (TeX rule), so `x^23` is rejected
  functions   \\sin \\cos \\tan \\cot \\sec \\csc \\arcsin \\arccos \\arctan \\sinh \\cosh \\tanh
              \\ln \\log \\log_b \\exp ; `\\sin^2 x` = (sin x)^2 ; `\\sin^{-1}` = asin
  student     postfix ' on a ( ) group or a parenthesised function call; prefix \\frac{d}{dx}

Decisions
  1  \\log without base is base 10; \\log_b x = log(x)/log(b); \\ln is natural.
  2  \\sqrt[n]{a}, n an odd integer and `a` a number: the REAL root (`\\sqrt[3]{-8}` = -2), and so
     is a rational power with an odd denominator of a negative number (`(-8)^{1/3}` = -2). For a
     symbolic radicand the principal branch is used (x^(1/n)); points where it is not real are
     outside the real domain and skipped by the verifier.
  3  Unbraced function argument = a run of numbers, single letters (not `e`) and \\pi, each with an
     optional ^power. The run STOPS at a group, `e`, \\sqrt, \\frac, another function, `|`, a
     spacing command (`\\,` `\\quad` ...) or any operator; whatever follows multiplies the value:
       \\sin 2x = sin(2x)   \\sin x y = sin(xy)   \\sin x^2 = sin(x^2)
       \\sin x e^x = sin(x) e^x   \\sin x (x+1) = sin(x) (x+1)   \\sin x \\, x = sin(x) x
     If the argument starts with a group it IS that group (`\\sin(x)^2` = (sin x)^2); if it starts
     with \\frac, \\sqrt, `|`, `e` or a function it is that single factor (`\\ln|x|`,
     `\\sin\\cos x`).
  4  Letters are limited to ReadContext.letters; others are unknown symbols (so `g(x)` fails).
     `e` is always Euler's number; `i` and `d` are reserved (never symbols); `C` only when the
     context allows it (+C when integrating).

Ambiguity table (the ONE place where juxtaposition is decided: `_Reader.juxtapose`)
  Implicit multiplication is the juxtaposition of two factors. `ADJACENCY` is an explicit
  whitelist of (left factor kind -> right factor kind); a pair that is not listed is rejected as
  ambiguous. Rows:
   R1  anything followed by a NUMBER (`2x3`, `2 3`, `x^2 3`, `(x+1)2`, `\\pi 2`) -> reject
   R2  NUMBER followed by a purely numeric \\frac (`1\\frac12`, `3\\frac{1}{2}`) -> reject, since a
       mixed number reads as both 1+1/2 and 1*1/2 ("write 3/2 or 1 + 1/2"). `2\\frac{x}{3}` is fine.
   R3  NUMBER followed by a purely numeric group (`2(3)`, `2(1+2)`) -> reject. `2(x+1)` is fine.
   R4  a plain `|` directly after an operand -> reject (`2|x||y|`; use \\left|..\\right| or \\cdot)
       UNLESS the whole expression has exactly two plain bars, which can only pair with each other
       (`2|x|`, `x|x|`, `\\frac{1}{x|\\ln x|}`). Another bar group after a closed one is
       fine: `|x||y|`.
   R5  a plain closing `|` followed by an operand start while MORE plain bars follow
       (`|2|x|+1|`, `|x|y|z|`) -> reject: it could open a nested bar. `|x|y` alone is fine.
   R6  `a / b c`, `a \\div b c`: implicit multiplication after a division sign -> reject (`\\frac`)
   R7  `\\frac{d}{dx}` takes only a ( ) group, or a single letter/function factor with its power
       (`x^2`, `e^{3x}`, `\\sin x`, `\\sin(x)`). A numeric start (`\\frac{d}{dx} 4x`), \\frac,
       \\sqrt or `|` -> reject ("use parentheses: \\frac{d}{dx}(4x)"); so is a factor directly
       following a non-group operand (`\\frac{d}{dx} x^2 \\sin x`) or a power/prime after a
       group operand.
   R7b a non-group `\\frac{d}{dx}` operand followed by ANY operator or factor
       (`\\frac{d}{dx}x^2 + 3x`, `\\frac{d}{dx}x^2 \\cdot x`) -> reject;
       only the end of input or a closer may follow
   R8  a prime after anything but a ( ) group or a parenthesised function call -> reject; and a
       primed group directly after a number, letter or group (`x(x+1)'`: is it (x(x+1))'?) ->
       reject, unless the expression has two or more primed factors (the product rule:
       `(x^2)'e^x + x^2(e^x)'`) or follows a function (`\\sin x (e^x)'`)
   R9b base `e` only: an unbraced superscript glued (no space) to a letter, digit, group or
       command (`e^2x`, `e^2(x+1)`, `e^2\\sin x`, `e^xy`, `e^x2`) -> reject; a gap or braces make a
       product. With a LETTER exponent a glued group/command is fine (`e^x(x+1)`, `e^x\\sin x`).
       Every other base is a product by TeX's one-token rule: `x^2y`, `x^2e^{3x}`, `(x-2)^2(x+2)`,
       `2^3x`. Function powers (`\\sin^2x`) are exempt.
   R11 an unbraced function argument may not span a space between LETTERS (`\\sin x y`, `\\sin x x`:
       write `\\sin xy` or `\\sin(x)y`); a coefficient then a space is fine (`\\cos 2 x`)
   R12 a function power must be a positive integer, or -1 on the six trig functions (`\\sin^{-2}x`
       is rejected)
   R10 a function argument that is numeric only (`\\cos 2\\sqrt{x}`, `\\ln 2(x+1)`), or a single
       \\frac / \\sqrt / `e` / `|..|` argument followed by another factor (`\\cos\\frac12 x`,
       `\\sin e x`) -> reject ("use parentheses"). `\\sin x e^x` is fine: the run has a letter.
   R9  a second superscript (`x^2^3`), a subscript outside \\log_b, a decimal unbraced exponent
  Everything else in the table is accepted as plain multiplication.
"""

import math
from dataclasses import dataclass
from enum import StrEnum
from typing import NamedTuple

import sympy
from sympy import Derivative, Expr, Integer, Rational

from notebook_tutor.verifier.latex.context import ReadContext, real_symbol
from notebook_tutor.verifier.latex.domain import Condition, Domain, Op
from notebook_tutor.verifier.latex.errors import ParseFailure, Reason
from notebook_tutor.verifier.latex.functions import (
    apply_function,
    function_conditions,
    inverse_function,
)
from notebook_tutor.verifier.latex.tokens import Kind, Token

MAX_NESTING = 40
MAX_PRIMES = 4
MAX_NUMBER_BITS = 100_000
MAX_SYMBOLIC_INTEGER_EXPONENT = 1000
_OPENING = {Kind.LPAREN: Kind.RPAREN, Kind.LBRACKET: Kind.RBRACKET}
_OPERAND_STARTS = {
    Kind.NUM, Kind.LETTER, Kind.PI, Kind.FUNC, Kind.FRAC, Kind.SQRT,
    Kind.LPAREN, Kind.LBRACKET, Kind.ABS_OPEN,
}  # fmt: skip


class Piece(StrEnum):
    """Kind of a factor, for the adjacency table."""

    NUMBER = "number"
    SYMBOL = "letter or pi"
    GROUP = "( ) group"
    FRACTION = "fraction"
    ROOT = "root"
    FUNCTION = "function application"
    ABSOLUTE = "absolute value"
    DERIVATIVE = "derivative"
    BAR = "bar"


_RIGHT_PIECE = {
    Kind.NUM: Piece.NUMBER,
    Kind.LETTER: Piece.SYMBOL,
    Kind.PI: Piece.SYMBOL,
    Kind.LPAREN: Piece.GROUP,
    Kind.LBRACKET: Piece.GROUP,
    Kind.FRAC: Piece.FRACTION,
    Kind.SQRT: Piece.ROOT,
    Kind.FUNC: Piece.FUNCTION,
    Kind.ABS_OPEN: Piece.ABSOLUTE,
    Kind.BAR: Piece.BAR,
}
_PLAIN = frozenset(
    {Piece.SYMBOL, Piece.GROUP, Piece.FRACTION, Piece.ROOT, Piece.FUNCTION, Piece.ABSOLUTE}
)
# The whitelist (rows R1, R4 follow from what is ABSENT: NUMBER never appears on the right and
# BAR only after ABSOLUTE). R2/R3 are conditional on the right factor, checked in `juxtapose`.
ADJACENCY: dict[Piece, frozenset[Piece]] = {
    Piece.NUMBER: _PLAIN,
    Piece.SYMBOL: _PLAIN,
    Piece.GROUP: _PLAIN,
    Piece.FRACTION: _PLAIN,
    Piece.ROOT: _PLAIN,
    Piece.FUNCTION: _PLAIN,
    Piece.DERIVATIVE: _PLAIN,
    Piece.ABSOLUTE: _PLAIN | {Piece.BAR},
}


@dataclass(frozen=True)
class Factor:
    value: Expr
    piece: Piece
    primed: bool = False  # a derivative prime was applied to it (see juxtapose)


class Read(NamedTuple):
    """What the reader produces: the expression AND the real domain it was written with."""

    expr: Expr
    domain: Domain


def read_expression(tokens: list[Token], context: ReadContext) -> Read:
    """Read ALL of `tokens` as one expression (leftover tokens are an error)."""
    reader = _Reader(tokens, context)
    value = reader.expression()
    if reader.peek() is not None:
        raise ParseFailure(f"unexpected {reader.peek()!s}")
    return Read(value, Domain(tuple(dict.fromkeys(reader.conditions))))


def _ambiguous(detail: str) -> ParseFailure:
    return ParseFailure(detail, Reason.AMBIGUOUS_NOTATION)


class _Reader:
    def __init__(self, tokens: list[Token], context: ReadContext) -> None:
        self.tokens = list(tokens)
        self.index = 0
        self.context = context
        self.depth = 0
        self.abs_depth = 0
        self.conditions: list[Condition] = []

    # -- token helpers -------------------------------------------------------------------
    def peek(self, offset: int = 0) -> Token | None:
        position = self.index + offset
        return self.tokens[position] if position < len(self.tokens) else None

    def kind(self) -> Kind | None:
        token = self.peek()
        return token.kind if token else None

    def advance(self) -> Token:
        token = self.peek()
        if token is None:
            raise ParseFailure("the expression ends too early")
        self.index += 1
        return token

    def expect(self, kind: Kind) -> None:
        token = self.advance()
        if token.kind is not kind:
            raise ParseFailure(f"expected {kind.value!r} but found {token!s}")

    def require(self, op: Op, expr: Expr) -> None:
        """Register a real-domain condition BEFORE SymPy builds (and simplifies) the node."""
        condition = Condition(op, expr)
        if condition.is_constant and condition.exact_at({}) is True:
            return
        self.conditions.append(condition)

    def power(self, base: Expr, exponent: Expr) -> Expr:
        """base**exponent with its domain conditions registered (see `checked_power`)."""
        if base.is_Number and base.is_negative and exponent.is_Rational and not exponent.is_Integer:
            if exponent.q % 2 == 1:  # odd root of a negative number: the REAL root, as \\sqrt[3]
                return checked_power(sympy.real_root(base, exponent.q), Integer(exponent.p))
        value = checked_power(base, exponent)
        if exponent.is_Integer:
            if exponent < 0:
                self.require(Op.NONZERO, base)
        elif exponent.is_Number:
            self.require(Op.POSITIVE if exponent < 0 else Op.NONNEGATIVE, base)
        elif base.is_positive is not True:
            self.require(Op.POSITIVE, base)
        return value

    # -- expressions ---------------------------------------------------------------------
    def expression(self) -> Expr:
        self.depth += 1
        if self.depth > MAX_NESTING:
            raise ParseFailure("expression is nested too deeply", Reason.TOO_COMPLEX)
        total = self.term()
        while self.kind() in (Kind.PLUS, Kind.MINUS):
            sign = 1 if self.advance().kind is Kind.PLUS else -1
            total = total + sign * self.term()
        self.depth -= 1
        return total

    def term(self) -> Expr:
        sign = 1
        if self.kind() in (Kind.PLUS, Kind.MINUS):
            sign = 1 if self.advance().kind is Kind.PLUS else -1
        return sign * self.product()

    def product(self) -> Expr:
        left = self.power_factor()
        value = left.value
        while True:
            kind = self.kind()
            if kind in (Kind.TIMES, Kind.DIV):
                self.advance()
                left = self.power_factor()
                if kind is Kind.DIV:
                    self.require(Op.NONZERO, left.value)
                value = value * left.value if kind is Kind.TIMES else value / left.value
                if kind is Kind.DIV and self.starts_factor():
                    raise _ambiguous("ambiguous multiplication after '/': use \\frac")
            elif self.starts_factor():
                left = self.juxtapose(left)
                value = value * left.value
            else:
                return value

    def starts_factor(self) -> bool:
        kind = self.kind()
        if kind is Kind.BAR:
            return self.abs_depth == 0  # inside |...| a plain bar closes it
        return kind in _OPERAND_STARTS

    def juxtapose(self, left: Factor) -> Factor:
        """THE adjacency rule: parse the factor that follows `left` without an operator, or
        reject the pair (see the ambiguity table in the module docstring)."""
        token = self.peek()
        right_piece = _RIGHT_PIECE[token.kind]
        bar_ok = right_piece is Piece.BAR and self.plain_bars() == 2  # R4: unambiguous pairing
        if right_piece not in ADJACENCY[left.piece] and not bar_ok:
            raise _ambiguous(_adjacency_message(left.piece, right_piece))
        right = self.power_factor()
        if (
            right.primed
            and left.piece in (Piece.SYMBOL, Piece.GROUP)  # (c u)' = c u': a number is fine
            and self.primed_groups() < 2  # `(x^2)'e^x + x^2(e^x)'` is the product rule, not x(x+1)'
        ):
            raise _ambiguous(
                "ambiguous prime: x(x+1)' could be (x(x+1))'; use parentheses or \\cdot"
            )
        if left.piece is Piece.NUMBER and right.value.is_number:
            if right.piece is Piece.FRACTION:
                raise _ambiguous("ambiguous mixed number: write 3/2 or 1 + 1/2")
            if right.piece is Piece.GROUP:
                raise _ambiguous("ambiguous product of a number and a numeric group: use \\cdot")
        return right

    def primed_groups(self) -> int:
        """How many separate primed factors the whole expression has (`(f)'` once, `(f)''` once)."""
        kinds = [token.kind for token in self.tokens]
        return sum(
            1
            for i, k in enumerate(kinds)
            if k is Kind.PRIME and (i == 0 or kinds[i - 1] is not Kind.PRIME)
        )

    def plain_bars(self) -> int:
        return sum(1 for token in self.tokens if token.kind is Kind.BAR)

    def power_factor(self) -> Factor:
        base, primeable = self.atom()
        primes = 0
        while self.kind() is Kind.PRIME:
            primes += 1
            if primes > MAX_PRIMES:
                raise ParseFailure("too many primes", Reason.TOO_COMPLEX)
            if not primeable:
                raise _ambiguous("a prime is only allowed after a ( ) group or f(...) call")
            if not self.context.allow_derivatives:
                raise ParseFailure("derivatives are not allowed here", Reason.UNSUPPORTED_NOTATION)
            self.advance()
            base = Factor(
                Derivative(base.value, real_symbol(self.context.variable)), Piece.DERIVATIVE, True
            )
        if self.kind() is Kind.CARET:
            self.advance()
            written = self.peek() if self.kind() is not Kind.LBRACE else None
            exponent = self.script_argument()
            glued_to = base
            base = Factor(self.power(base.value, exponent), base.piece)
            if self.kind() is Kind.CARET:
                raise _ambiguous("double superscript is ambiguous; use braces")
            self.reject_glued_superscript(glued_to, written)
        return base

    def reject_glued_superscript(self, base: Factor, exponent: Token | None) -> None:
        """R9b, base `e` only: `e^2x` reads as e^2 * x or e^(2x). Any other base follows TeX's
        one-token rule and is a product (`x^2y`, `(x-2)^2(x+2)`, `2^3x`). With a digit exponent
        a glued letter, digit, group or command is rejected (`e^2x`, `e^2(x+1)`, `e^2\\sin x`);
        with a letter exponent only a glued letter or digit is (`e^xy`, `e^x2`), because `e^x(x+1)`
        and `e^x\\sin x` cannot be mistaken for a coefficient. A gap or braces say product."""
        following = self.peek()
        if exponent is None or following is None or following.gap:
            return
        if not (base.piece is Piece.SYMBOL and base.value == sympy.E):
            return
        glued = {Kind.LETTER, Kind.NUM}
        if exponent.kind is Kind.NUM:
            glued |= {Kind.LPAREN, Kind.LBRACKET, Kind.FUNC, Kind.FRAC, Kind.SQRT, Kind.PI}
        if following.kind in glued:
            raise _ambiguous("ambiguous e^..: write e^{2}x, e^2 x or e^{2x}")

    def atom(self) -> tuple[Factor, bool]:
        """(factor, may be followed by primes)."""
        token = self.peek()
        if token is None:
            raise ParseFailure("the expression ends too early")
        kind = token.kind
        if kind is Kind.NUM:
            self.advance()
            return Factor(Rational(token.text), Piece.NUMBER), False
        if kind is Kind.LETTER:
            self.advance()
            return Factor(self.letter(token.text), Piece.SYMBOL), False
        if kind is Kind.PI:
            self.advance()
            return Factor(sympy.pi, Piece.SYMBOL), False
        if kind in _OPENING:
            return Factor(self.group(), Piece.GROUP), True
        if kind in (Kind.BAR, Kind.ABS_OPEN):
            return Factor(self.absolute_value(), Piece.ABSOLUTE), False
        if kind is Kind.FRAC:
            return self.fraction(), False
        if kind is Kind.SQRT:
            return Factor(self.square_root(), Piece.ROOT), False
        if kind is Kind.FUNC:
            return self.function()
        raise ParseFailure(f"unexpected {token!s}")

    def letter(self, name: str) -> Expr:
        if name == "e":
            return sympy.E
        if name in ("i", "d"):
            raise ParseFailure(
                f"{name!r} is reserved (complex numbers / derivative notation): not supported here",
                Reason.UNSUPPORTED_NOTATION,
            )
        allowed = self.context.letters
        if name == "c" and self.context.allow_constant and (allowed is None or "c" not in allowed):
            return real_symbol("C")  # lowercase c is the constant unless the problem uses a `c`
        if name == "C":
            if not self.context.allow_constant:
                raise ParseFailure(
                    "unknown symbol 'C' (only allowed as +C when integrating)",
                    Reason.UNKNOWN_SYMBOL,
                )
        elif allowed is not None and name not in allowed:
            raise ParseFailure(f"unknown symbol {name!r}", Reason.UNKNOWN_SYMBOL)
        return real_symbol(name)

    def group(self) -> Expr:
        closing = _OPENING[self.advance().kind]
        inner = self.expression()
        self.expect(closing)
        return inner

    def absolute_value(self) -> Expr:
        opener = self.advance()
        self.abs_depth += 1
        inner = self.expression()
        self.abs_depth -= 1
        closer = self.peek()
        if closer is None or closer.kind not in (Kind.BAR, Kind.ABS_CLOSE):
            raise ParseFailure("unclosed |...|")
        self.advance()
        if closer.kind is Kind.BAR and opener.kind is Kind.BAR:
            following = self.peek()
            more_bars = any(t.kind is Kind.BAR for t in self.tokens[self.index + 1 :])
            if following is not None and following.kind in _OPERAND_STARTS and more_bars:
                raise _ambiguous("ambiguous |...|: use \\left| and \\right| or \\cdot")
        return sympy.Abs(inner)

    # -- fractions, derivatives, roots ---------------------------------------------------
    def fraction(self) -> Factor:
        self.advance()
        if self.is_derivative_operator():
            return self.derivative()
        numerator = self.script_argument()
        denominator = self.script_argument()
        self.require(Op.NONZERO, denominator)
        return Factor(numerator / denominator, Piece.FRACTION)

    def is_derivative_operator(self) -> bool:
        pattern = [Kind.LBRACE, Kind.LETTER, Kind.RBRACE, Kind.LBRACE, Kind.LETTER, Kind.LETTER]
        window = self.tokens[self.index : self.index + 7]
        return (
            len(window) == 7
            and [t.kind for t in window[:6]] == pattern
            and window[6].kind is Kind.RBRACE
            and window[1].text == "d"
            and window[4].text == "d"
            and window[5].text == self.context.variable
        )

    def derivative(self) -> Factor:
        """`\\frac{d}{dx} operand`, operand per ambiguity row R7."""
        if not self.context.allow_derivatives:
            raise ParseFailure("derivatives are not allowed here", Reason.UNSUPPORTED_NOTATION)
        self.index += 7
        hint = "use parentheses: \\frac{d}{dx}(...)"
        kind = self.kind()
        if kind in _OPENING:
            operand = self.group()
            if self.kind() in (Kind.CARET, Kind.PRIME):
                raise _ambiguous(f"ambiguous derivative extent: {hint}")
        elif kind in (Kind.LETTER, Kind.PI, Kind.FUNC):
            operand = self.power_factor().value
            if not self.ends_operand():
                raise _ambiguous(f"ambiguous derivative extent: {hint}")
        else:
            raise _ambiguous(f"ambiguous derivative operand: {hint}")
        return Factor(Derivative(operand, real_symbol(self.context.variable)), Piece.DERIVATIVE)

    def ends_operand(self) -> bool:
        """R-ddx-continuation: only the end of the input or a closing/separating token may follow
        a non-group `\\frac{d}{dx}` operand; any operator or factor makes its extent unclear."""
        following = self.peek()
        if following is None:
            return True
        if following.kind is Kind.BAR:
            return self.abs_depth > 0
        return following.kind in (
            Kind.RPAREN, Kind.RBRACKET, Kind.RBRACE, Kind.EQUALS, Kind.COMMA, Kind.OR,
            Kind.ABS_CLOSE,
        )  # fmt: skip

    def square_root(self) -> Expr:
        token = self.advance()
        if token.text == "√":
            argument = self.group() if self.kind() in _OPENING else self.script_argument()
            return self.power(argument, Rational(1, 2))
        index = None
        if self.kind() is Kind.LBRACKET:
            self.advance()
            index = self.expression()
            self.expect(Kind.RBRACKET)
        argument = self.script_argument()
        if index is None:
            return self.power(argument, Rational(1, 2))
        if index.is_Integer and index % 2 == 1 and argument.is_number:
            return sympy.real_root(argument, int(index))  # decision 2: the real root
        return self.power(argument, 1 / index)

    # -- functions -----------------------------------------------------------------------
    def function(self) -> tuple[Factor, bool]:
        name = self.advance().text
        base = None
        if self.kind() is Kind.UNDERSCORE:
            self.advance()
            base = self.script_argument()
        exponent = None
        if self.kind() is Kind.CARET:
            self.advance()
            exponent = self.script_argument()
        parenthesised = self.kind() in _OPENING
        argument = self.function_argument()
        inverse = exponent is not None and exponent == -1
        for op, expr in function_conditions(name, argument, base, inverse):
            self.require(op, expr)
        value = apply_function(name, argument, base)
        if exponent is not None:
            if not inverse and not (exponent.is_Integer and exponent > 0):
                raise _ambiguous("a function can only be raised to a positive integer (or ^{-1})")
            value = inverse_function(name, argument) if inverse else self.power(value, exponent)
        return Factor(value, Piece.FUNCTION), parenthesised and exponent is None

    def function_argument(self) -> Expr:
        """Decision 3: group, or run of numbers/letters/pi, or one other factor."""
        token = self.peek()
        if token is None:
            raise ParseFailure("a function needs an argument")
        if token.kind in _OPENING:
            return self.group()
        hint = "use parentheses around the argument"
        if self.in_run(token, first=True):
            start = self.index
            first = self.power_factor()
            value = first.value
            while (following := self.peek()) is not None and self.in_run(following, first=False):
                # `2 x` / `\\pi x` (a coefficient, then a space) is fine; `x y` / `x x` is not
                after_letter = self.tokens[self.index - 1].kind is Kind.LETTER
                if following.gap and after_letter:
                    raise _ambiguous(f"ambiguous function argument (a space inside it): {hint}")
                first = self.juxtapose(first)
                value = value * first.value
            has_letter = any(t.kind is Kind.LETTER for t in self.tokens[start : self.index])
            if not has_letter and self.starts_factor():
                raise _ambiguous(f"ambiguous function argument: {hint}")
            return value
        if token.kind in (Kind.FRAC, Kind.SQRT, Kind.BAR, Kind.ABS_OPEN, Kind.FUNC, Kind.LETTER):
            value = self.power_factor().value  # `e`, \frac, \sqrt, |x|, a nested function
            if self.starts_factor():
                raise _ambiguous(f"ambiguous function argument: {hint}")
            return value
        raise ParseFailure("a function needs an argument")

    @staticmethod
    def in_run(token: Token, *, first: bool) -> bool:
        """May `token` belong to an unbraced argument run? (`e` and spaced tokens end it.)"""
        if token.spaced and not first:
            return False
        if token.kind is Kind.LETTER:
            return token.text != "e"
        return token.kind in (Kind.NUM, Kind.PI)

    # -- script arguments ----------------------------------------------------------------
    def script_argument(self) -> Expr:
        """TeX argument of ^ _ \\frac \\sqrt: a braced expression or exactly one token."""
        token = self.peek()
        if token is None:
            raise ParseFailure("the expression ends too early")
        if token.kind is Kind.LBRACE:
            self.advance()
            inner = self.expression()
            self.expect(Kind.RBRACE)
            return inner
        if token.kind is Kind.NUM:
            if "." in token.text:
                raise _ambiguous("write a decimal exponent in braces")
            if len(token.text) > 1:  # TeX takes one digit; the rest stays for the caller
                self.tokens[self.index] = Token(Kind.NUM, token.text[1:])
                return Integer(token.text[0])
            self.advance()
            return Integer(token.text)
        if token.kind in (Kind.LETTER, Kind.PI):
            return self.atom()[0].value
        raise ParseFailure(f"expected a single token or {{...}} but found {token!s}")


def _adjacency_message(left: Piece, right: Piece) -> str:
    if right is Piece.NUMBER:
        return "ambiguous product with a number (write the number first or use \\cdot)"
    if right is Piece.BAR:
        return "ambiguous bar after an operand: use \\left| and \\right| or \\cdot"
    return f"ambiguous juxtaposition of {left.value} and {right.value}: use \\cdot"


def checked_power(base: Expr, exponent: Expr) -> Expr:
    """base**exponent, refusing numbers whose exact value would be astronomically large."""
    if exponent.is_Number:
        try:
            magnitude = float(abs(exponent))
        except OverflowError:
            magnitude = math.inf
        if base.is_Number and base not in (0, 1, -1):
            digits = max(abs(base.p), abs(base.q), 2) if base.is_Rational else 2
            if magnitude * math.log2(digits) > MAX_NUMBER_BITS:
                raise ParseFailure("number too large", Reason.TOO_COMPLEX)
        elif not base.is_Number and magnitude > MAX_SYMBOLIC_INTEGER_EXPONENT:
            raise ParseFailure("exponent too large", Reason.TOO_COMPLEX)
    return base**exponent
