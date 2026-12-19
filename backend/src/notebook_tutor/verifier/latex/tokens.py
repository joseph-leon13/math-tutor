r"""Tokenizer of the strict LaTeX subset. Anything it does not know is an error, never skipped.

Only whitespace and the whitelisted spacing commands (`\\,` `\;` `\\:` `\\!` `\\ ` `\\quad`
`\\qquad`) are ignored, and they never merge tokens (`2 \\, 3` is two numbers, not 23).
"""

import re
from dataclasses import dataclass, replace
from enum import StrEnum

from notebook_tutor.verifier.latex.errors import ParseFailure, Reason

MAX_LATEX_LENGTH = 500


class Kind(StrEnum):
    NUM = "number"
    LETTER = "letter"
    PI = "pi"
    FUNC = "function"
    FRAC = "frac"
    SQRT = "sqrt"
    TIMES = "times"
    DIV = "div"
    PLUS = "plus"
    MINUS = "minus"
    CARET = "^"
    UNDERSCORE = "_"
    EQUALS = "="
    COMMA = ","
    OR = "or"
    EMPTY_SET = "empty set"
    PM = "pm"
    PRIME = "'"
    LPAREN = "("
    RPAREN = ")"
    LBRACKET = "["
    RBRACKET = "]"
    LBRACE = "{"
    RBRACE = "}"
    BAR = "|"
    ABS_OPEN = "left|"
    ABS_CLOSE = "right|"


@dataclass(frozen=True)
class Token:
    """`spaced` marks a token that follows a spacing command (`\\,` `\\quad` ...); the reader
    ignores it except that an unbraced function argument stops there. `gap` is the weaker flag for
    plain whitespace too (an unbraced superscript glued to a letter, `x^2y`, is ambiguous)."""

    kind: Kind
    text: str
    spaced: bool = False
    gap: bool = False  # any whitespace (or spacing command) separates it from the previous token

    def __str__(self) -> str:
        return self.text


_NUMBER = re.compile(r"\d+(?:\.\d+)?|\.\d+", re.ASCII)
_COMMAND_NAME = re.compile(r"[A-Za-z]+")
_SPACING = {",", ";", ":", "!", " "}
_SPACING_WORDS = {"quad", "qquad"}
_FUNCTIONS = {
    "sin", "cos", "tan", "cot", "sec", "csc",
    "arcsin", "arccos", "arctan",
    "sinh", "cosh", "tanh",
    "ln", "log", "exp",
}  # fmt: skip
_COMMANDS = {
    "frac": Kind.FRAC, "dfrac": Kind.FRAC, "tfrac": Kind.FRAC,
    "sqrt": Kind.SQRT,
    "cdot": Kind.TIMES, "times": Kind.TIMES, "div": Kind.DIV,
    "pi": Kind.PI, "pm": Kind.PM, "prime": Kind.PRIME,
    "varnothing": Kind.EMPTY_SET, "emptyset": Kind.EMPTY_SET,
}  # fmt: skip
_OPERATORS = {
    "+": Kind.PLUS, "-": Kind.MINUS, "*": Kind.TIMES, "/": Kind.DIV, "^": Kind.CARET,
    "_": Kind.UNDERSCORE, "=": Kind.EQUALS, ",": Kind.COMMA, ";": Kind.COMMA, "'": Kind.PRIME,
    "(": Kind.LPAREN, ")": Kind.RPAREN, "[": Kind.LBRACKET, "]": Kind.RBRACKET,
    "{": Kind.LBRACE, "}": Kind.RBRACE, "|": Kind.BAR,
}  # fmt: skip
_UNICODE = {
    "−": [Kind.MINUS], "–": [Kind.MINUS], "—": [Kind.MINUS],
    "×": [Kind.TIMES], "·": [Kind.TIMES], "⋅": [Kind.TIMES],
    "÷": [Kind.DIV], "π": [Kind.PI], "′": [Kind.PRIME],
}  # fmt: skip
_SUPERSCRIPT_DIGITS = {"²": "2", "³": "3"}
_DELIMITER_SIDES = {"left": "open", "right": "close", "bigl": "open", "bigr": "close"}
_SIZE_COMMANDS = re.compile(r"(?:left|right|[bB]ig(?:g)?[lr]?)$")
_OPENERS = {"(": Kind.LPAREN, "[": Kind.LBRACKET}
_CLOSERS = {")": Kind.RPAREN, "]": Kind.RBRACKET}


def tokenize(text: str) -> list[Token]:
    """Tokens of `text`, or ParseFailure naming the first thing outside the notation."""
    if len(text) > MAX_LATEX_LENGTH:
        raise ParseFailure(
            f"expression longer than {MAX_LATEX_LENGTH} characters", Reason.TOO_COMPLEX
        )
    tokens: list[Token] = []
    position = 0
    spacing_pending = False
    gap_pending = False
    while position < len(text):
        before = len(tokens)
        char = text[position]
        if char.isspace():
            position += 1
            gap_pending = True
            continue
        if char == "\\":
            position = _command(text, position + 1, tokens)
        elif char.isascii() and (char.isdigit() or char == "."):
            position = _number_or_period(text, position, tokens)
        elif char.isascii() and char.isalpha():
            tokens.append(Token(Kind.LETTER, char))
            position += 1
        elif char in _SUPERSCRIPT_DIGITS:
            tokens += [Token(Kind.CARET, "^"), Token(Kind.NUM, _SUPERSCRIPT_DIGITS[char])]
            position += 1
        elif char == "√":
            tokens.append(Token(Kind.SQRT, "√"))
            position += 1
        elif char in _UNICODE:
            tokens += [Token(kind, char) for kind in _UNICODE[char]]
            position += 1
        elif char in _OPERATORS:
            tokens.append(Token(_OPERATORS[char], char))
            position += 1
        else:
            raise ParseFailure(f"unsupported character {char!r}", Reason.UNSUPPORTED_NOTATION)
        if len(tokens) == before:  # a spacing command: no token, but the next one is `spaced`
            spacing_pending = gap_pending = True
        elif spacing_pending or gap_pending:
            tokens[before] = replace(tokens[before], spaced=spacing_pending, gap=True)
            spacing_pending = gap_pending = False
    return _fold_prime_scripts(tokens)


def _fold_prime_scripts(tokens: list[Token]) -> list[Token]:
    """OCR writes primes as `^{\\prime}` or `^\\prime`: fold those into PRIME tokens."""
    folded: list[Token] = []
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token.kind is Kind.CARET:
            braced = index + 1 < len(tokens) and tokens[index + 1].kind is Kind.LBRACE
            start = index + (2 if braced else 1)
            end = start
            while end < len(tokens) and tokens[end].kind is Kind.PRIME:
                end += 1
            closed = not braced or (end < len(tokens) and tokens[end].kind is Kind.RBRACE)
            if end > start and closed:
                folded.extend(tokens[start:end])
                index = end + (1 if braced else 0)
                continue
        folded.append(token)
        index += 1
    return folded


def _number_or_period(text: str, position: int, tokens: list[Token]) -> int:
    match = _NUMBER.match(text, position)
    if match:
        tokens.append(Token(Kind.NUM, match[0]))
        return match.end()
    if text[position + 1 :].strip() == "":  # a sentence-ending period is not math
        return len(text)
    raise ParseFailure("unsupported character '.'", Reason.UNSUPPORTED_NOTATION)


def _command(text: str, position: int, tokens: list[Token]) -> int:
    """Handle the backslash command starting at `position`; return the next position."""
    if position >= len(text):
        raise ParseFailure("dangling backslash", Reason.MALFORMED)
    if text[position] in _SPACING:
        return position + 1
    match = _COMMAND_NAME.match(text, position)
    if not match:
        raise ParseFailure(f"unsupported command \\{text[position]}", Reason.UNSUPPORTED_NOTATION)
    name, end = match[0], match.end()
    if name in _SPACING_WORDS:
        return end
    if name == "therefore":
        if tokens:
            raise ParseFailure("\\therefore only starts a statement", Reason.UNSUPPORTED_NOTATION)
        return end  # a statement marker, not math
    if name in _FUNCTIONS:
        tokens.append(Token(Kind.FUNC, name))
    elif name in _COMMANDS:
        tokens.append(Token(_COMMANDS[name], "\\" + name))
    elif name in ("text", "mathrm"):
        return _word_group(text, name, end, tokens)
    elif _SIZE_COMMANDS.match(name):
        return _sized_delimiter(text, name, end, tokens)
    else:
        raise ParseFailure(f"unsupported command \\{name}", Reason.UNSUPPORTED_NOTATION)
    return end


_TEXT_WORDS = {
    "or": Kind.OR,
    "no solution": Kind.EMPTY_SET,
    "no real solution": Kind.EMPTY_SET,
}


def _word_group(text: str, name: str, position: int, tokens: list[Token]) -> int:
    """The only words: `\\text{or}`, `\\text{no solution}`, `\\text{no real solution}` and
    `\\mathrm{e}` (Euler's number), `\\mathrm{d}` and `\\mathrm{C}`."""
    match = re.compile(r"\s*\{([A-Za-z ]*)\}").match(text, position)
    word = " ".join(match[1].split()) if match else ""
    if name == "text" and word in _TEXT_WORDS:
        tokens.append(Token(_TEXT_WORDS[word], word))
    elif name == "mathrm" and word in ("e", "d", "C"):
        tokens.append(Token(Kind.LETTER, word))
    else:
        raise ParseFailure(f"unsupported \\{name}{{{word}}}", Reason.UNSUPPORTED_NOTATION)
    return match.end()


def _sized_delimiter(text: str, name: str, position: int, tokens: list[Token]) -> int:
    """`\\left( \\right) \\big| ...`: a size command must be followed by a real delimiter."""
    match = re.compile(r"\s*([()\[\]|])").match(text, position)
    if not match:
        raise ParseFailure(f"\\{name} must be followed by ( ) [ ] or |", Reason.MALFORMED)
    char = match[1]
    side = _DELIMITER_SIDES.get(name.lower().replace("bigg", "big"), "either")
    if char == "|":
        kind = {"open": Kind.ABS_OPEN, "close": Kind.ABS_CLOSE, "either": Kind.BAR}[side]
    elif char in _OPENERS and side != "close":
        kind = _OPENERS[char]
    elif char in _CLOSERS and side != "open":
        kind = _CLOSERS[char]
    else:
        raise ParseFailure(f"\\{name} does not fit the delimiter {char!r}", Reason.MALFORMED)
    tokens.append(Token(kind, char))
    return match.end()
