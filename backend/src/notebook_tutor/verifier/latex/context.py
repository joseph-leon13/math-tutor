"""What a piece of LaTeX is allowed to mean, decided by the caller (never by the text)."""

from dataclasses import dataclass

from sympy import Symbol

RESERVED_LETTERS = frozenset("eiCd")  # Euler's e, imaginary i, constant C, derivative d


def real_symbol(name: str) -> Symbol:
    """THE place a verifier symbol is created. Every symbol is real, so that d|x|/dx = sign(x),
    sqrt(x**2) = |x| and friends are decidable. A test forbids Symbol(...) elsewhere."""
    return Symbol(name, real=True)


@dataclass(frozen=True)
class ReadContext:
    """Per-read permissions.

    letters: letters that may appear as symbols (None = any letter except the reserved ones,
        used for problem statements, which define the vocabulary). `e` is always Euler's number;
        `i` and `d` are never symbols, and `C` only with `allow_constant`.
    allow_derivatives: student steps only: postfix primes and prefix `\\frac{d}{dx}`.
    allow_constant: `C` is the constant of integration (integrate steps only).
    allow_pm: `\\pm` is accepted (solve steps only).
    """

    variable: str
    letters: frozenset[str] | None = None
    allow_derivatives: bool = False
    allow_constant: bool = False
    allow_pm: bool = False
