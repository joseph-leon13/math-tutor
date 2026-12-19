"""Strict reader for a closed subset of LaTeX (see reader.py for the language)."""

from notebook_tutor.verifier.latex.context import RESERVED_LETTERS, ReadContext, real_symbol
from notebook_tutor.verifier.latex.domain import (
    EVERYWHERE,
    Condition,
    Domain,
    Emptiness,
    Op,
    domain_of,
)
from notebook_tutor.verifier.latex.errors import ParseFailure, Reason
from notebook_tutor.verifier.latex.reader import Read, read_expression
from notebook_tutor.verifier.latex.tokens import MAX_LATEX_LENGTH, Kind, Token, tokenize

__all__ = [
    "MAX_LATEX_LENGTH",
    "RESERVED_LETTERS",
    "EVERYWHERE",
    "Condition",
    "Domain",
    "Emptiness",
    "domain_of",
    "Kind",
    "Op",
    "ParseFailure",
    "Reason",
    "Read",
    "ReadContext",
    "real_symbol",
    "Token",
    "read_expression",
    "tokenize",
]
