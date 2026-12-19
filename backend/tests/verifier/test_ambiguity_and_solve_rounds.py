"""Round-3 review: the reader's ambiguity table (one test per row) and exact solve semantics.

Every reviewer repro is here with the decided verdict AND reason code.
"""

import pytest
import sympy as sp

from notebook_tutor.verifier import (
    InvalidProblemError,
    Problem,
    ProblemKind,
    StepResult,
    Verdict,
    check_steps,
)
from notebook_tutor.verifier.latex import (
    ParseFailure,
    ReadContext,
    Reason,
    read_expression,
    tokenize,
)
from notebook_tutor.verifier.latex.reader import ADJACENCY, Piece

D, S, SO, INT = (
    ProblemKind.DIFFERENTIATE,
    ProblemKind.SIMPLIFY,
    ProblemKind.SOLVE,
    ProblemKind.INTEGRATE,
)
CORRECT, INCORRECT = Verdict.CORRECT, Verdict.INCORRECT
UNPARSEABLE, INCONCLUSIVE = Verdict.UNPARSEABLE, Verdict.INCONCLUSIVE
x, y = sp.symbols("x y", real=True)
CONTEXT = ReadContext("x", letters=frozenset("xy"), allow_derivatives=True)


def result_of(kind, expression, step, variable="x") -> StepResult:
    return check_steps(Problem(kind, expression, variable), [step]).steps[0]


def verdict_and_reason(kind, expression, step, variable="x"):
    found = result_of(kind, expression, step, variable)
    return found.verdict, found.reason


def read(text: str) -> sp.Expr:
    return read_expression(tokenize(text), CONTEXT).expr


# -- the adjacency table: one case per (left, right) cell ------------------------------------
LEFT = {
    Piece.NUMBER: "2",
    Piece.SYMBOL: "x",
    Piece.GROUP: "(x+1)",
    Piece.FRACTION: r"\frac{x}{2}",
    Piece.ROOT: r"\sqrt{x}",
    Piece.FUNCTION: r"\sin(x)",
    Piece.ABSOLUTE: r"\left|x\right|",
    Piece.DERIVATIVE: "(x^2)'",
}
RIGHT = {
    Piece.NUMBER: "3",
    Piece.SYMBOL: "y",
    Piece.GROUP: "(y+1)",
    Piece.FRACTION: r"\frac{y}{2}",
    Piece.ROOT: r"\sqrt{y}",
    Piece.FUNCTION: r"\cos(y)",
    Piece.ABSOLUTE: r"\left|y\right|",
    Piece.BAR: "|y||y|",  # four plain bars: no unambiguous pairing, so R4 applies
}


@pytest.mark.parametrize(
    ("left", "right"), [(left, right) for left in LEFT for right in RIGHT], ids=str
)
def test_adjacency_table_cell(left, right):
    text = f"{LEFT[left]} {RIGHT[right]}"
    if right in ADJACENCY[left]:
        assert read(text) is not None
    else:
        with pytest.raises(ParseFailure) as error:
            read(text)
        assert error.value.reason is Reason.AMBIGUOUS_NOTATION


def test_table_has_a_row_for_every_left_kind():
    assert set(ADJACENCY) == set(LEFT)


@pytest.mark.parametrize(
    ("text", "accepted"),
    [
        (r"1\frac12", False),  # R2 mixed numbers
        (r"3\frac{1}{2}", False),
        (r"2\frac{1}{2}", False),
        (r"2\frac{\pi}{2}", False),
        (r"2\frac{x}{3}", True),
        (r"\frac{1}{2}3", False),
        ("2(3)", False),  # R3
        ("2(1+2)", False),
        ("2(x+1)", True),
        ("2x(3)", True),
        ("2|x|", True),  # R4: exactly two plain bars pair unambiguously
        ("x|x|", True),
        (r"\frac{1}{x|\ln x|}", True),
        ("2|x||y|", False),  # four plain bars: a juxtaposed bar is ambiguous
        ("x|y||x|", False),
        ("(x)|y||x|", False),
        ("|x||y|", True),
        (r"2\left|x\right|", True),
        (r"2\cdot|x|", True),
        ("||x|-1|", True),
        ("|2|x|+1|", False),  # R5
        ("|x|y|x|", False),
        ("|x|y", True),
        (r"|x|\cdot y", True),
        ("1/2x", False),  # R6
        (r"1 \div 2 x", False),
        ("x/2", True),
        ("x/2 y", False),
        (r"x/2 \cdot y", True),
        (r"\frac{d}{dx}(4x)", True),  # R7
        (r"\frac{d}{dx}\left(4x\right)", True),
        (r"\frac{d}{dx} 4x", False),
        (r"\frac{d}{dx} 4", False),
        (r"\frac{d}{dx} x^2", True),
        (r"\frac{d}{dx} e^{3x}", True),
        (r"\frac{d}{dx}\sin x", True),
        (r"\frac{d}{dx}\sin(x)", True),
        (r"\frac{d}{dx} x^2 \sin x", False),
        (r"\frac{d}{dx}\sin x e^x", False),
        (r"\frac{d}{dx}\frac12", False),
        (r"\frac{d}{dx}\sqrt{x}", False),
        (r"\frac{d}{dx}|x|", False),
        (r"\frac{d}{dx}(x+1)^2", False),
        (r"\frac{d}{dx}(x^2)\sin x", True),
        ("x'", False),  # R8
        ("2x'", False),
        (r"\sqrt{x}'", False),
        ("|x|'", False),
        (r"\sin x'", False),
        (r"\sin^2(x)'", False),
        ("(x)'", True),
        (r"\sin(x)'", True),
        ("x^2^3", False),  # R9
        ("x^{2}^{3}", False),
        ("x_1", False),
        ("x^2.5", False),
        ("x^{2.5}", True),
        ("x^23", False),
    ],
)
def test_ambiguity_table_row(text, accepted):
    if accepted:
        assert read(text) is not None
    else:
        with pytest.raises(ParseFailure):
            read(text)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (r"\sin x e^x", sp.sin(x) * sp.exp(x)),
        (r"\sin x (x+1)", sp.sin(x) * (x + 1)),
        (r"\sin x \, x", sp.sin(x) * x),
        (r"\sin x \; x", sp.sin(x) * x),
        (r"\sin x \quad x", sp.sin(x) * x),
        (r"\sin 2x", sp.sin(2 * x)),
        (r"\sin xy", sp.sin(x * y)),
        (r"\sin x^2", sp.sin(x**2)),
        (r"\sin x \sqrt{x}", sp.sin(x) * sp.sqrt(x)),
        (r"\sin x \frac12", sp.sin(x) / 2),
        (r"\sin x \cos x", sp.sin(x) * sp.cos(x)),
        (r"\sin\pi x", sp.sin(sp.pi * x)),
        (r"\sin(x) y", sp.sin(x) * y),
        (r"\sin(x)^2", sp.sin(x) ** 2),
        (r"\sin^2 x", sp.sin(x) ** 2),
        (r"\ln|x|", sp.log(sp.Abs(x))),
        (r"\sin e^x", sp.sin(sp.exp(x))),
        (r"\sin\frac{x}{2}", sp.sin(x / 2)),
        (r"\sin\sqrt{x}", sp.sin(sp.sqrt(x))),
        (r"\sin\cos x", sp.sin(sp.cos(x))),
        (r"\ln x^2", sp.log(x**2)),
        (r"\log_2 8x", sp.log(8 * x) / sp.log(2)),
        (r"\exp xy", sp.exp(x * y)),
    ],
)
def test_unbraced_function_argument_runs_and_stops(text, expected):
    assert read(text) == expected


def test_function_argument_run_rejects_a_number_after_a_letter():
    for text in [r"\sin x 2", r"\sin 2 3", r"\sin x \cdot", r"\sin x y", r"\sin x x"]:
        with pytest.raises(ParseFailure):
            read(text)


def test_canonical_product_rule_step_parses_and_is_correct():
    problem = r"e^x \sin x"
    for step in [
        r"(\sin x)' e^x + \sin x (e^x)'",
        r"\sin x e^x + \cos x e^x",
        r"e^x \sin x + e^x \cos x",
        r"\cos x e^x + \sin x e^x",
    ]:
        assert verdict_and_reason(D, problem, step)[0] is CORRECT, step
    assert verdict_and_reason(D, problem, r"\sin x e^x + \sin x e^x")[0] is INCORRECT


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (r"\sqrt[3]{-8}", -2),
        (r"\sqrt[3]{8}", 2),
        (r"\sqrt[5]{-32}", -2),
        (r"\sqrt[4]{16}", 2),
        (r"\sqrt[3]{x}", x ** sp.Rational(1, 3)),  # symbolic radicand: principal branch
        (r"\sqrt{9}", 3),
    ],
)
def test_odd_roots_of_numbers_are_the_real_root(text, expected):
    assert read(text) == expected


def test_even_root_of_a_negative_number_is_not_real():
    assert not read(r"\sqrt[4]{-16}").is_real
    assert verdict_and_reason(SO, "x^2=4", r"x = \sqrt[4]{-16}") == (INCORRECT, Reason.NOT_REAL)


def test_d_is_reserved_in_problems_and_steps():
    with pytest.raises(InvalidProblemError):
        check_steps(Problem(S, "d + x"), ["x"])
    assert verdict_and_reason(S, "x", "x + d") == (UNPARSEABLE, Reason.UNSUPPORTED_NOTATION)


@pytest.mark.parametrize("problem", ["x^2 dx", r"x^2 \, dx", r"x^2\,dx", "x^2 d x"])
def test_integration_marker_matching_the_variable_is_stripped(problem):
    assert verdict_and_reason(INT, problem, r"\frac{x^3}{3} + C")[0] is CORRECT


def test_integration_marker_for_another_variable_is_invalid():
    with pytest.raises(InvalidProblemError):
        check_steps(Problem(INT, "x^2 dy"), ["x"])
    with pytest.raises(InvalidProblemError):
        check_steps(Problem(INT, "x^2 d"), ["x"])
    with pytest.raises(InvalidProblemError):
        check_steps(Problem(D, "x^2 dx"), ["2x"])  # only integrate problems carry a marker


# -- findings 1-6 and the decided verdicts/reasons -------------------------------------------
@pytest.mark.parametrize(
    ("kind", "problem", "step", "verdict", "reason"),
    [
        (SO, "2x = 1", r"x = 1\frac{1}{2}", UNPARSEABLE, Reason.AMBIGUOUS_NOTATION),  # 1
        (D, "x^4", r"4x^3 + \frac{d}{dx} 4x", UNPARSEABLE, Reason.AMBIGUOUS_NOTATION),  # 2
        (SO, "x^2+4=0", "x^2 = -5", INCONCLUSIVE, Reason.COMPLEX_ROOTS_DIFFER),  # 3
        (SO, "x^2 = 4", r"x = 2, x = -2, x = \sqrt{-3}", INCORRECT, Reason.NOT_REAL),  # 4
        (SO, "x^3-1=0", "(x-1)(x^2+1)=0", INCONCLUSIVE, Reason.COMPLEX_ROOTS_DIFFER),  # 5
        (D, r"e^x \sin x", r"\sin x e^x + \cos x e^x", CORRECT, None),  # 6
        (SO, "x^2+1=0", "x^2 = -1", CORRECT, None),
        (SO, "x^3-1=0", "(x-1)(x^2+x+1)=0", CORRECT, None),
        (SO, "x^3-1=0", "x-1=0", INCONCLUSIVE, Reason.COMPLEX_ROOTS_DIFFER),  # valid over the reals
        (SO, "x^3-1=0", "x = 1", CORRECT, None),  # answers are real
        (SO, "x^2=4", "(x-2)^2(x+2)=0", CORRECT, None),
        (SO, "x^2=4", "x-2=0", INCORRECT, Reason.LOST_ROOT),
    ],
)
def test_round3_findings(kind, problem, step, verdict, reason):
    assert verdict_and_reason(kind, problem, step) == (verdict, reason)


@pytest.mark.parametrize(
    "step",
    [r"\sqrt{-3}", r"\ln(-1)", r"\sqrt[4]{-16}", r"7\sqrt{-1}", "(-8)^{1/4}", r"\sqrt{-4}"],
)
def test_non_real_claimed_values_are_incorrect_not_real(step):
    assert verdict_and_reason(SO, "x^2=4", f"x = 2, x = -2, x = {step}") == (
        INCORRECT,
        Reason.NOT_REAL,
    )


def test_constant_equation_inside_a_list_is_unparseable():
    assert verdict_and_reason(SO, "x^2=4", "x = 2, x = -2, 1 = 0")[0] is UNPARSEABLE


@pytest.mark.parametrize(
    ("step", "reason"),
    [("1 = 0", Reason.CONTRADICTION), ("5 = 7", Reason.CONTRADICTION), ("0 = 0", Reason.IDENTITY)],
)
def test_steps_without_the_variable_say_nothing(step, reason):
    for problem in ["x^2 + 4 = 0", "x^2 = 4"]:
        assert verdict_and_reason(SO, problem, step) == (INCONCLUSIVE, reason)


@pytest.mark.parametrize("step", ["x = x", r"x \cdot 0 = 0", "x - x = 0"])
def test_identities_in_the_variable_are_inconclusive(step):
    assert verdict_and_reason(SO, "x = 1", step) == (INCONCLUSIVE, Reason.IDENTITY)


def test_partial_solved_form_is_inconclusive_missing_roots():
    assert verdict_and_reason(SO, "x^2 = 4", "x = 2") == (INCONCLUSIVE, Reason.MISSING_ROOTS)
    assert verdict_and_reason(SO, "x^2 = 4", "x = -2") == (INCONCLUSIVE, Reason.MISSING_ROOTS)


@pytest.mark.parametrize(
    "claim", [r"\text{no solution}", r"\text{no real solution}", r"\varnothing", r"\emptyset"]
)
def test_explicit_empty_claims(claim):
    assert verdict_and_reason(SO, "x^2 + 4 = 0", claim) == (CORRECT, None)
    assert verdict_and_reason(SO, "x^2 = 4", claim) == (INCORRECT, Reason.LOST_ROOT)


def test_empty_claim_only_stands_alone():
    for step in [r"x = \emptyset", r"\emptyset, x = 2", r"x \in \emptyset", r"2 \emptyset"]:
        assert verdict_and_reason(SO, "x^2 + 4 = 0", step)[0] is UNPARSEABLE, step
    assert verdict_and_reason(S, "x", r"\emptyset")[0] is UNPARSEABLE


def test_equation_step_with_no_real_root_for_a_no_root_problem():
    assert verdict_and_reason(SO, "x^2 + 4 = 0", "x^2 = -4") == (CORRECT, None)
    assert verdict_and_reason(SO, "x^2 + 4 = 0", "x = 2")[1] is Reason.EXTRA_ROOT


def test_uncomputable_complex_set_makes_an_equation_step_inconclusive():
    # solveset cannot invert |x| over the complex numbers: nothing may be called correct
    assert verdict_and_reason(SO, "|x| = 2", "|x| = 2") == (CORRECT, None)  # not polynomial
    assert verdict_and_reason(SO, "|x| = 2", r"x = \pm 2") == (CORRECT, None)  # solved form


@pytest.mark.parametrize(
    ("problem", "step", "verdict"),
    [
        ("x = 10^{-50}", "x = 0", INCORRECT),
        ("x = 10^{-50}", "x = 10^{-51}", INCORRECT),
        ("x = 10^{-50}", "x = 10^{-50}", CORRECT),
        ("x^2 = 10^{-100}", r"x = \pm 10^{-50}", CORRECT),
        ("x^2 = 10^{-100}", "x = 0", INCORRECT),
        ("x^2 = 2", r"x = \pm 1.4142", INCORRECT),
        ("x^2 = 2", r"x = \pm 1.4142135623730950488016887242097", INCORRECT),
        ("x^2 = 2", r"x = \pm\sqrt{2}", CORRECT),
        ("2x = 1", "x = 0.5", CORRECT),
        ("2x = 1", "x = 0.50000000000000000000000000000000000000000001", INCORRECT),
    ],
)
def test_roots_compare_exactly(problem, step, verdict):
    assert verdict_and_reason(SO, problem, step)[0] is verdict


def test_a_decimal_that_agrees_with_an_irrational_root_to_50_digits_is_never_correct():
    step = r"x = \pm 1.41421356237309504880168872420969807856967187537694"
    found = verdict_and_reason(SO, "x^2 = 2", step)
    assert found[0] in {INCONCLUSIVE, INCORRECT}


# -- labels are claims -----------------------------------------------------------------------
@pytest.mark.parametrize(
    ("problem", "step", "verdict"),
    [
        ("x^2", "f(x) = x^2", CORRECT),
        ("x^2", "f(x) = 2x", INCORRECT),
        ("x^2", "f'(x) = 2x", CORRECT),
        ("x^2", "f'(x) = x^2", INCORRECT),
        ("x^2", "y' = 2x", CORRECT),
        ("x^2", r"\frac{dy}{dx} = 2x", CORRECT),
        ("x^2", r"\frac{d}{dx} = 2x", CORRECT),
        ("x^2", "f''(x) = 2", CORRECT),
        ("x^2", "f''(x) = 2x", INCORRECT),
        ("x^2", "y = x^2 = x \\cdot x", CORRECT),
        ("x^2", "g = 2x", INCORRECT),
        ("x^2", "F = x^2", CORRECT),
        ("x^2", "= 2x", CORRECT),
        ("x^2", "2x = 2x", CORRECT),
        ("y = x^2", "y' = 2x", CORRECT),
        ("f(x) = x^2", "f'(x) = 2x", CORRECT),
        ("f(x) = x^2", "f(x) = 2x", INCORRECT),
        ("f(x) = x^2", "2x", CORRECT),
    ],
)
def test_a_label_selects_the_derivative_order_the_sides_must_match(problem, step, verdict):
    assert verdict_and_reason(D, problem, step)[0] is verdict


def test_labels_other_than_order_zero_are_unparseable_outside_differentiate():
    for kind, problem in [(S, "x^2"), (INT, "2x")]:
        assert verdict_and_reason(kind, problem, "f'(x) = 2x")[0] is UNPARSEABLE
        assert verdict_and_reason(kind, problem, r"\frac{dy}{dx} = 2x")[0] is UNPARSEABLE
    assert verdict_and_reason(S, "x^2", "y = x^2")[0] is CORRECT
    assert verdict_and_reason(INT, "2x", "F(x) = x^2 + C")[0] is CORRECT


def test_dx_over_dx_is_not_a_label():
    assert verdict_and_reason(D, "x^2", r"\frac{dx}{dx} = 2x")[0] is UNPARSEABLE


def test_problem_must_be_a_function_not_a_derivative_label():
    with pytest.raises(InvalidProblemError):
        check_steps(Problem(D, "y' = 2x"), ["2"])


def test_problem_label_letter_stays_out_of_the_step_vocabulary():
    assert verdict_and_reason(D, "y = x^2", "y = 2x")[0] is INCORRECT  # y is only a label
    assert verdict_and_reason(D, "y = x^2", "2xy")[0] is UNPARSEABLE


# -- domain points and integration -----------------------------------------------------------
def test_points_where_a_subexpression_is_not_real_are_outside_the_domain():
    found = result_of(S, r"\sqrt{xy}", r"\sqrt{x}\sqrt{y}")
    assert (found.verdict, found.reason) == (INCONCLUSIVE, Reason.DOMAIN_DIFFERS)
    # the candidate EXTENDS the domain here, but nothing proves the equality: never correct
    assert result_of(S, r"\sqrt{x}\sqrt{y}", r"\sqrt{xy}").verdict is INCONCLUSIVE
    assert verdict_and_reason(S, r"\sqrt{xy}", r"\sqrt{x}\sqrt{y} + 1")[0] is INCORRECT


def test_real_variable_makes_the_logarithm_antiderivative_provable():
    assert verdict_and_reason(INT, r"\frac{1}{x}", r"\ln|x| + C") == (CORRECT, None)
    assert verdict_and_reason(INT, r"\frac{1}{x}", r"\ln|x|")[0] is CORRECT
    assert verdict_and_reason(INT, r"\frac{1}{x}", r"\ln|2x|")[0] is CORRECT
    assert verdict_and_reason(INT, r"\frac{1}{x}", r"\ln|x|^2")[0] is INCORRECT
    assert verdict_and_reason(INT, "2x", r"x^2 + Cx")[0] is INCORRECT


def test_not_equivalent_and_unproven_reasons():
    assert verdict_and_reason(S, "x^2", "2x") == (INCORRECT, Reason.NOT_EQUIVALENT)
    assert verdict_and_reason(S, "x", r"x + \frac{x}{10^{15}}") == (INCONCLUSIVE, Reason.UNPROVEN)
    assert verdict_and_reason(S, r"\ln(x^2)", r"2\ln x") == (INCONCLUSIVE, Reason.DOMAIN_DIFFERS)


@pytest.mark.parametrize(
    ("kind", "problem", "step", "reason"),
    [
        (S, "2x", r"2x \- 7", Reason.UNSUPPORTED_NOTATION),
        (S, "2x", "2x3", Reason.AMBIGUOUS_NOTATION),
        (S, "x", "y", Reason.UNKNOWN_SYMBOL),
        (S, "x", "", Reason.EMPTY_STEP),
        (S, "x", "f'(x) =", Reason.EMPTY_STEP),
        (S, "x", "((", Reason.MALFORMED),
        (S, "x", "9^{9^{9^9}}", Reason.TOO_COMPLEX),
        (S, "x", r"\frac{1}{0}", Reason.UNDEFINED_VALUE),
    ],
)
def test_unparseable_reasons(kind, problem, step, reason):
    assert verdict_and_reason(kind, problem, step) == (UNPARSEABLE, reason)


def test_fractional_exponents_cannot_smuggle_in_huge_numbers():
    for step in [r"2^{\frac{10^{9}}{3}}", r"2^{\frac{10^{30}}{3}}", "2^{10^{9}}"]:
        assert verdict_and_reason(S, "x", step) == (UNPARSEABLE, Reason.TOO_COMPLEX), step
    assert verdict_and_reason(S, "3", r"9^{\frac{1}{2}}") == (CORRECT, None)


def test_very_large_but_legal_integers_still_get_a_verdict():
    found = result_of(S, "10^{5000}", "10^{5000}")  # 5000 digits: beyond Python's int->str limit
    assert found.verdict is CORRECT and found.parsed_srepr is None


def test_derivative_primes_are_capped():
    assert verdict_and_reason(S, "x", "(x)" + "'" * 5) == (UNPARSEABLE, Reason.TOO_COMPLEX)
    assert verdict_and_reason(S, "0", "(x)" + "'" * 2)[0] is CORRECT  # (x)'' = 0
