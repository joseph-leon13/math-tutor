"""Standalone exact practice. These checks do not generate mastery events."""

import re
from dataclasses import dataclass
from functools import cache

from sympy import ImmutableMatrix, Rational, eye
from sympy.stats import Binomial, Die, E, P, variance

from notebook_tutor.labs.calculus import check_field, check_ode, triangular_integral


@dataclass(frozen=True)
class Exercise:
    id: str
    title: str
    prompt: str
    hint: str
    matrix: tuple[tuple[int, ...], ...] | None = None
    rows: int = 1
    columns: int = 1
    decimal_places: int | None = None
    category: str = "Linear algebra"
    symbolic: bool = False


_DEPENDENT = ((2, 1, 3), (4, 2, 6))
_SQUARE = ((3, 1), (1, 1))
_EXERCISES = (
    Exercise(
        "rref",
        "Row reduction",
        "Find the reduced row echelon form of A.",
        "Scale each pivot to 1. Clear its column above and below the pivot.",
        _DEPENDENT,
        2,
        3,
    ),
    Exercise(
        "rank",
        "Rank",
        "Find the rank of A.",
        "Count pivot columns after row reduction.",
        _DEPENDENT,
    ),
    Exercise(
        "determinant",
        "Determinant",
        "Compute det(A).",
        "Subtract the product of the off-diagonal entries from the diagonal product.",
        _SQUARE,
    ),
    Exercise(
        "inverse",
        "Inverse",
        "Find the inverse of A.",
        "Try reducing [A | I] until the left side becomes I.",
        _SQUARE,
        2,
        2,
    ),
    Exercise(
        "eigenvalues",
        "Eigenvalues",
        "List all eigenvalues in any order. Include algebraic multiplicity.",
        "For triangular matrices, inspect the factors of the characteristic polynomial.",
        ((2, 1, 0), (0, 2, 0), (0, 0, -1)),
        1,
        3,
    ),
    Exercise(
        "svd",
        "Singular value decomposition",
        "Factor A = U Σ Vᵀ. Enter the three matrices in order with decreasing singular values.",
        "V has orthonormal eigenvectors of AᵀA as columns. Each column of U is Avᵢ / σᵢ.",
        ((0, 3), (2, 0)),
        2,
        6,
    ),
    Exercise(
        "tail",
        "Binomial tail",
        "Flip a fair coin three times. What is the probability of at least two heads?",
        "Count outcomes with exactly two heads and exactly three heads.",
        category="Probability",
    ),
    Exercise(
        "expectation",
        "Expected value",
        "Roll a fair six-sided die. If X is the result, find E[X²].",
        "Square each possible result before averaging.",
        category="Probability",
    ),
    Exercise(
        "variance",
        "Variance",
        "Let X count heads in three independent fair coin flips. Find Var(X).",
        "The variances of independent indicators add.",
        category="Probability",
    ),
    Exercise(
        "die",
        "Rounded probability",
        "What is the probability of rolling a six on one fair six-sided die?",
        "Keep the probability as a fraction until the final division.",
        decimal_places=3,
        category="Probability",
    ),
    Exercise(
        "tie",
        "Rounding a tie",
        "What is the probability of three heads in three independent fair coin flips?",
        "Multiply the probabilities for the three independent events.",
        decimal_places=2,
        category="Probability",
    ),
    Exercise(
        "sample-variance",
        "Sample variance",
        "Find the unbiased sample variance of 1, 3, 5, 7.",
        "Divide the sum of squared deviations by the sample size minus one.",
        category="Statistics",
    ),
    Exercise(
        "mean",
        "Sample mean",
        "Find the mean of 3, 4, 7, 8, 12.",
        "What total would five copies of the mean give?",
        category="Statistics",
    ),
    Exercise(
        "gradient",
        "Gradient",
        "For f(x,y) = x²y + 3xy², give the gradient as a row in x, y order.",
        "Hold the other variable fixed in each partial derivative.",
        category="Multivariable",
        columns=2,
        symbolic=True,
    ),
    Exercise(
        "jacobian",
        "Jacobian",
        "Find the Jacobian of F(x,y) = (x² + y, xy). Use one row per output.",
        "Each row differentiates one output with respect to x, then y.",
        category="Multivariable",
        rows=2,
        columns=2,
        symbolic=True,
    ),
    Exercise(
        "hessian",
        "Hessian",
        "Find the Hessian of f(x,y) = x²y + 3xy² in x, y order.",
        "Compute the gradient, then differentiate each component. Check the mixed partials.",
        category="Multivariable",
        rows=2,
        columns=2,
        symbolic=True,
    ),
    Exercise(
        "triangle",
        "Double integral",
        "Integrate x + y over 0 ≤ y ≤ x ≤ 1.",
        "Hold x fixed and integrate in y from zero to x first.",
        category="Multivariable",
    ),
    Exercise(
        "growth",
        "Exponential growth",
        "Solve y′ = 3y with y(0) = 2. Give y(x) in exponential form.",
        "Which part of the exponential sets its value at zero?",
        category="Differential equations",
        symbolic=True,
    ),
    Exercise(
        "acceleration",
        "Initial velocity",
        "Solve y″ = 6x with y(0) = 4 and y′(0) = 2. Give y(x).",
        "Integrate twice. Each initial condition fixes one constant.",
        category="Differential equations",
        symbolic=True,
    ),
)
EXERCISES = {exercise.id: exercise for exercise in _EXERCISES}

# Only convert bounded digit groups to integers. Never hand user text to SymPy.
_NUMBER = re.compile(r"([+-]?)([0-9]{1,9})(?:/([0-9]{1,9})|\.([0-9]{1,9}))?")


def parse_number(text: str) -> Rational:
    number = re.sub(r"^([+-]?)\.", r"\g<1>0.", text.strip())
    match = _NUMBER.fullmatch(number)
    if not match:
        raise ValueError(
            "Use an integer, a fraction (-1/2) or a decimal (0.5), up to nine digits per part."
        )
    sign, whole, denominator, decimal = match.groups()
    if decimal:
        numerator = int(whole + decimal)
        divisor = 10 ** len(decimal)
    else:
        numerator = int(whole)
        divisor = int(denominator or "1")
    if not divisor:
        raise ValueError("A denominator cannot be zero.")
    return Rational(-numerator if sign == "-" else numerator, divisor)


@cache
def _probabilities() -> dict[str, Rational]:
    die = Die("D", 6)
    heads = Binomial("H", 3, Rational(1, 2))
    return {
        "tail": P(heads >= 2),
        "expectation": E(die**2),
        "variance": variance(heads),
        "die": P(die > 5),
        "tie": P(heads > 2),
    }


def _rounded(value: Rational, places: int) -> Rational:
    """Nearest decimal with ties away from zero, without binary floats."""
    scale = 10**places
    units, remainder = divmod(abs(value.p) * scale, value.q)
    if remainder * 2 >= value.q:
        units += 1
    return Rational(-units if value < 0 else units, scale)


def _valid_svd(matrix: ImmutableMatrix, answer: ImmutableMatrix) -> bool:
    # Check the defining equations, allowing sign changes in paired singular vectors.
    n = matrix.rows
    u, sigma, vt = answer[:, :n], answer[:, n : 2 * n], answer[:, 2 * n :]
    return bool(
        sigma.is_diagonal()
        and sigma[0, 0] >= sigma[1, 1] >= 0
        and u.T * u == eye(n)
        and vt * vt.T == eye(n)
        and u * sigma * vt == matrix
    )


def check(exercise: Exercise, cells: list[list[str]]) -> bool:
    if len(cells) != exercise.rows or any(len(row) != exercise.columns for row in cells):
        raise ValueError(f"Expected {exercise.rows} rows of {exercise.columns} entries.")
    if exercise.symbolic:
        if exercise.category == "Differential equations":
            return check_ode(exercise.id, cells[0][0])
        return check_field(exercise.id, cells)
    answer = ImmutableMatrix([[parse_number(text) for text in row] for row in cells])
    if exercise.id == "triangle":
        return answer[0, 0] == triangular_integral()
    if exercise.id in {"sample-variance", "mean"}:
        samples = (1, 3, 5, 7) if exercise.id == "sample-variance" else (3, 4, 7, 8, 12)
        mean = Rational(sum(samples), len(samples))
        expected = (
            mean
            if exercise.id == "mean"
            else sum((x - mean) ** 2 for x in samples) / (len(samples) - 1)
        )
        return answer[0, 0] == expected
    if exercise.matrix is None:
        expected = _probabilities()[exercise.id]
        if exercise.decimal_places is not None:
            expected = _rounded(expected, exercise.decimal_places)
        return answer[0, 0] == expected

    matrix = ImmutableMatrix(exercise.matrix)
    match exercise.id:
        case "rref":
            return answer == matrix.rref()[0]
        case "rank":
            return answer[0, 0] == matrix.rank()
        case "determinant":
            return answer[0, 0] == matrix.det()
        case "inverse":
            return answer == matrix.inv()
        case "eigenvalues":
            return sorted(answer) == sorted(matrix.eigenvals(multiple=True))
        case "svd":
            return _valid_svd(matrix, answer)
        case _:
            raise ValueError("Unknown matrix exercise.")
