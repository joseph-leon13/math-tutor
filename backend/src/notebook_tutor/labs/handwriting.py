"""Bounded answer notation. Every character must belong to the stated answer."""

import re

from notebook_tutor.ink_cleanup import normalize_latex

_MATRIX = re.compile(r"\\begin\{(bmatrix|pmatrix|matrix)\}(.*?)\\end\{\1\}", re.DOTALL)
_SIZED = re.compile(r"\\left\s*(\[|\()(.*?)\\right\s*(\]|\))", re.DOTALL)
_ARRAY = re.compile(r"\\begin\{array\}\s*\{([clr]{1,6})\}(.*?)\\end\{array\}", re.DOTALL)
_FRACTION = re.compile(
    r"([+-]?)\s*\\(?:d|t)?frac\s*\{\s*([0-9]{1,9})\s*\}\s*\{\s*([0-9]{1,9})\s*\}"
)


def _cell(text: str) -> str:
    value = text.strip().replace("−", "-")
    match = _FRACTION.fullmatch(value)
    if match:
        sign, top, bottom = match.groups()
        return f"{sign}{top}/{bottom}"
    if not value or len(value) > 64:
        raise ValueError("Write a nonempty entry of at most 64 characters.")
    return value


def _grid(text: str, *, rows: int, columns: int) -> list[list[str]]:
    source = text.strip()
    sized = _SIZED.fullmatch(source)
    if sized:
        if (sized[1], sized[3]) not in {("[", "]"), ("(", ")")}:
            raise ValueError("Use matching delimiters.")
        source = sized[2].strip()
    array = _ARRAY.fullmatch(source)
    if array and len(array[1]) != columns:
        raise ValueError("The array column specification does not match the requested dimensions.")
    matrix = array or _MATRIX.fullmatch(source)
    if matrix:
        lines = matrix[2].split(r"\\")
        cells = [line.split("&") for line in lines]
    elif sized and (rows > 1 or columns == 1):
        raise ValueError("Use an array or matrix inside these delimiters.")
    elif rows == 1 and columns == 1:
        cells = [[source]]
    else:
        # Explicit separators only. Whitespace may be part of one expression.
        if columns > 1 and rows == 1 and (source.startswith("(") and source.endswith(")")):
            source = source[1:-1]
        elif source.startswith("[") and source.endswith("]"):
            source = source[1:-1]
        cells = [line.split(",") for line in source.split(";")]
    if len(cells) != rows or any(len(row) != columns for row in cells):
        raise ValueError(f"Expected {rows} rows of {columns} entries. Use commas and semicolons.")
    return [[_cell(x) for x in row] for row in cells]


def read_answer(latex: str, *, rows: int, columns: int, svd: bool) -> list[list[str]]:
    if not 1 <= len(latex) <= 500:
        raise ValueError("Write a single answer within 500 characters.")
    text = normalize_latex(latex)
    if svd and "|" in text:
        parts = text.split("|")
        if len(parts) != 3:
            raise ValueError("Separate U, Σ and Vᵀ with two vertical bars.")
        factors = [_grid(part, rows=2, columns=2) for part in parts]
        return [[entry for matrix in factors for entry in matrix[i]] for i in range(2)]
    return _grid(text, rows=rows, columns=columns)
