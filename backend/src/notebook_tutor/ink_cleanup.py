"""Conservative cleanup of a single formula, before parsing or grading."""

import re

from notebook_tutor.verifier import ProblemKind

_DISPLAYS = ((r"\[", r"\]"), (r"\(", r"\)"), ("$$", "$$"), ("$", "$"))
_DELIMITER = re.compile(r"\\[\[\]()]|\$")
_LABEL = r"[fghyFGH]"
_ACCENT = re.compile(r"\\(?:dot|acute)(?![A-Za-z])\s*(?:\{\s*)*" + _LABEL)
_UNPRIMED = re.compile(rf"(?:^|=){_LABEL}(?:\([a-zA-Z]\))?(?==|$)")
_LAYOUT = re.compile(r"\\(?:left|right|[bB]ig(?:g)?[lr]?|quad|qquad)(?![A-Za-z])|\\[,;:! ]|\s|[{}]")


def prime_risk(latex: str, kind: ProblemKind) -> bool:
    """Inspect a copy only. Even a high-confidence reading may have lost a prime."""
    if _ACCENT.search(latex):
        return True
    return kind == ProblemKind.DIFFERENTIATE and bool(_UNPRIMED.search(_LAYOUT.sub("", latex)))


def _groups(text: str) -> dict[int, int] | None:
    """Map each opening brace to the index *after* its matching closing brace."""
    stack: list[int] = []
    ends: dict[int, int] = {}
    for index, char in enumerate(text):
        if char == "{":
            stack.append(index)
        elif char == "}":
            if not stack:
                return None
            ends[stack.pop()] = index + 1
    return None if stack else ends


def _atomic_command(text: str, ends: dict[int, int], start: int, stop: int) -> bool:
    """Only complete roots and fractions have unambiguous boundaries in a run."""
    for command, arity in ((r"\sqrt", 1), (r"\frac", 2), (r"\dfrac", 2), (r"\tfrac", 2)):
        if text.startswith(command, start):
            pos = start + len(command)
            for _ in range(arity):
                if pos not in ends or ends[pos] == pos + 2:
                    return False
                pos = ends[pos]
            return pos == stop
    return False


def _unwrap(text: str) -> str:
    for opening, closing in _DISPLAYS:
        if (
            text.startswith(opening)
            and text.endswith(closing)
            and len(text) > len(opening) + len(closing)
        ):
            body = text[len(opening) : -len(closing)].strip()
            if body and not _DELIMITER.search(body):
                return body

    # Escaped braces, line breaks, comments and multiple displays need a TeX parser.
    if re.search(r"\\[{}\\]|%", text) or _DELIMITER.search(text):
        return text
    ends = _groups(text)
    if not ends or 0 not in ends:
        return text
    if ends[0] == len(text):
        return text[1:-1].strip() or text

    # Paddle emits adjacent wrapped atoms such as {\frac{d}{dx}}{\sqrt{x}}.
    # Never flatten arbitrary juxtaposition: {2}{3} would become 23 and
    # {x+1}{y} would become x+1y. Leave arguments and scripts intact.
    pieces: list[str] = []
    pos = 0
    while pos < len(text):
        end = ends.get(pos)
        if end is None or not _atomic_command(text, ends, pos + 1, end - 1):
            return text
        pieces.append(text[pos + 1 : end - 1])
        pos = end
        while pos < len(text) and text[pos].isspace():
            pieces.append(text[pos])
            pos += 1
    return "".join(pieces)


def normalize_latex(raw: str) -> str:
    """Remove only redundant wrappers. Each successful pass strictly reduces length."""
    text = raw.strip()
    while (simpler := _unwrap(text)) != text:
        text = simpler
    return text


def reading_flags(latex: str, kind: ProblemKind) -> list[str]:
    flags = ["prime_risk"] if prime_risk(latex, kind) else []
    compact = re.sub(r"\s+", "", latex)
    if re.search(r"(?<![a-zA-Z])[vV](?=\(|\{|\d|x|\\left)", compact):
        flags.append("radical_risk")
    if re.search(r"\\(?:[dt]?frac|sqrt)(?![A-Za-z])|[/÷√]", compact):
        flags.append("grouping_risk")
    return flags
