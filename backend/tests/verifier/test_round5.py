"""Round-5 review: real symbols, exact domain gaps, domain-implied proofs, final-answer lists,
the polynomial-only complex rule, OCR vocabulary, reader rows, and both reviewer corpora."""

import ast
import runpy
from pathlib import Path

import pytest
import sympy as sp

import notebook_tutor
from notebook_tutor.verifier import Problem, ProblemKind, Verdict, check_steps
from notebook_tutor.verifier.latex import (
    ParseFailure,
    ReadContext,
    Reason,
    read_expression,
    tokenize,
)

D, S, SO, INT = (
    ProblemKind.DIFFERENTIATE,
    ProblemKind.SIMPLIFY,
    ProblemKind.SOLVE,
    ProblemKind.INTEGRATE,
)
CORRECT, INCORRECT = Verdict.CORRECT, Verdict.INCORRECT
UNPARSEABLE, INCONCLUSIVE = Verdict.UNPARSEABLE, Verdict.INCONCLUSIVE
x = sp.Symbol("x", real=True)


def vr(kind, problem, step, variable="x"):
    found = check_steps(Problem(kind, problem, variable), [step]).steps[0]
    return found.verdict, found.reason


# -- 1. every symbol is real and created in one place ----------------------------------------
SYMBOL_FACTORIES = {"Symbol", "symbols", "Dummy", "Wild", "var"}
ALLOWED_SYMBOL_FILES = {
    "context.py",  # real_symbol(): THE symbol factory
    "equivalence.py",  # Dummy(...): sign-assumption stand-ins used only inside a proof
}


def test_symbols_are_created_only_in_the_allowed_files():
    root = Path(notebook_tutor.__file__).parent
    for path in root.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Call):
                name = getattr(node.func, "id", getattr(node.func, "attr", ""))
                if name in SYMBOL_FACTORIES:
                    assert path.name in ALLOWED_SYMBOL_FILES, (path, name)


def test_reader_symbols_are_real():
    read = read_expression(tokenize("x + y"), ReadContext("x", letters=frozenset("xy")))
    assert all(symbol.is_real for symbol in read.expr.free_symbols)


@pytest.mark.parametrize(
    ("problem", "step", "verdict"),
    [
        ("|x|", "1", INCORRECT),  # reviewer: was inconclusive
        ("|x|", "-1", INCORRECT),
        ("|x|", "x", INCORRECT),
        ("|x|", r"\frac{x}{|x|}", CORRECT),
        ("|x|", r"\frac{|x|}{x}", CORRECT),
        (r"\ln|x|", r"-\frac{1}{x}", INCORRECT),
        (r"\ln|x|", r"\frac{1}{|x|}", INCORRECT),
        (r"\ln|x|", r"\frac{1}{x}", CORRECT),
        ("|x^2-4|", "2x", INCORRECT),
        ("|x^2-4|", r"\frac{2x(x^2-4)}{|x^2-4|}", CORRECT),
        (r"\sin|x|", r"\cos|x|", INCORRECT),
        (r"\sin|x|", r"\frac{x\cos|x|}{|x|}", CORRECT),
        (r"x\cdot|x|", "2|x|", CORRECT),
        (r"x\cdot|x|", "2x", INCORRECT),
        (r"\ln|\cos x|", r"-\tan x", CORRECT),
        (r"\ln|\sin x|", r"\cot x", CORRECT),
        (r"\ln|\sin x|", r"|\cot x|", INCORRECT),
        (r"\ln|\sec x + \tan x|", r"\sec x", CORRECT),
    ],
)
def test_derivatives_of_absolute_values_are_decidable(problem, step, verdict):
    assert vr(D, problem, step)[0] is verdict


# -- 2. domain gaps are exact ------------------------------------------------------------------
@pytest.mark.parametrize(
    ("problem", "step"),
    [
        (r"\sin x", r"\tan x\cos x"),  # removes the points cos x = 0 (periodic)
        (r"1", r"\sec^2 x - \tan^2 x"),
        ("x", r"\sqrt{x+5}^{2} - 5"),
        ("x^2", r"x^2 + 0\cdot\ln(x^2 - 0.0001)"),
        ("x", r"\frac{x^2}{x}"),
        (r"\ln(x^2)", r"2\ln x"),
        (r"\cos x", r"\frac{\sin x}{\tan x}"),
    ],
)
def test_a_step_that_loses_domain_is_at_most_domain_differs(problem, step):
    assert vr(S, problem, step) == (INCONCLUSIVE, Reason.DOMAIN_DIFFERS)


@pytest.mark.parametrize(
    ("problem", "step", "verdict", "reason"),
    [
        (r"\sqrt{x}", r"\frac{1}{2\sqrt{x}}", CORRECT, None),  # both exclude 0
        (r"x^3", r"3x^2", CORRECT, None),
        (r"x^3", r"3x^2 + 0\cdot\ln(x^2 - 0.0001)", INCONCLUSIVE, Reason.DOMAIN_DIFFERS),
        (r"x^2", r"2x + \frac{0}{x}", INCONCLUSIVE, Reason.DOMAIN_DIFFERS),
        (r"\tan x", r"\sec^2 x", CORRECT, None),
        (r"\tan x", r"\sec^2 x + \frac{0}{\cos x}", CORRECT, None),
        (r"\ln|x|", r"\frac{1}{x}", CORRECT, None),
        (r"\arcsin x", r"\frac{1}{\sqrt{1-x^2}}", CORRECT, None),
        (r"\sqrt[3]{x}", r"\frac{1}{3\sqrt[3]{x^2}}", CORRECT, None),
    ],
)
def test_differentiate_matches_the_derivatives_own_domain(problem, step, verdict, reason):
    assert vr(D, problem, step) == (verdict, reason)


def test_the_gap_is_exact_not_sampled():
    """A single removed point (x = 0) is never hit by random sampling; the set difference is."""
    assert vr(S, "x", r"\frac{x^2}{x}") == (INCONCLUSIVE, Reason.DOMAIN_DIFFERS)
    assert vr(S, r"\frac{x^2-1}{x-1}", "x+1") == (CORRECT, None)  # the step EXTENDS the domain


# -- 2b. proofs use the assumptions the domain implies -------------------------------------------
@pytest.mark.parametrize(
    ("kind", "problem", "step"),
    [
        (S, r"\sqrt{x^3}", r"x\sqrt{x}"),
        (S, r"\ln x + \ln(x+1)", r"\ln(x(x+1))"),
        (S, r"\ln(x^3)", r"3\ln x"),
        (S, r"\ln(x^2)", r"2\ln|x|"),
        (S, r"\frac{\sqrt{x}}{\sqrt{x-1}}", r"\sqrt{\frac{x}{x-1}}"),
        (D, r"\sqrt[3]{x}", r"\frac{1}{3\sqrt[3]{x^2}}"),
        (INT, r"\frac{1}{x^2-1}", r"\frac{1}{2}\ln\left|\frac{x-1}{x+1}\right| + C"),
        (INT, r"\frac{1}{x\ln x}", r"\ln|\ln x| + C"),
        (INT, r"\frac{1}{x}", r"\ln|x| + C"),
    ],
)
def test_symbolic_proofs_use_the_sign_assumptions_of_the_domain(kind, problem, step):
    assert vr(kind, problem, step) == (CORRECT, None)


def test_the_sample_points_reach_far_enough_to_catch_shifted_identities():
    # sqrt((x+5)^2) = |x+5|: equal to x+5 only for x >= -5
    assert vr(S, r"\sqrt{(x+5)^2}", "x+5")[0] is INCORRECT


# -- 3. final-answer lists are judged item by item -----------------------------------------------
@pytest.mark.parametrize(
    ("problem", "step", "verdict", "reason"),
    [
        ("x^2 = 4", "2 = x, -2 = x", CORRECT, None),  # c = x
        ("x^2 = 4", "2 = x, -2 = x, 5 = x", INCORRECT, Reason.EXTRA_ROOT),
        ("x^2 = 4", "(x) = 2, (x) = -2", CORRECT, None),
        ("x^2 = 4", "2 = x", INCONCLUSIVE, Reason.MISSING_ROOTS),
        (r"\frac{x}{x-1} = \frac{1}{x-1}", "1 = x", INCORRECT, Reason.EXTRANEOUS_ROOT),
        ("x^2 = 4", "x^2 = 4, x = 7", UNPARSEABLE, Reason.MIXED_LIST),
        ("x^2 = 4", "x = 2, x = -2, x - 5 = 0", UNPARSEABLE, Reason.MIXED_LIST),
        ("x^2 = 4", r"x - 2 = 0 \text{ or } x = -2", UNPARSEABLE, Reason.MIXED_LIST),
        (r"\sqrt{x} = x - 2", r"\sqrt{x} = x - 2, x = 1", UNPARSEABLE, Reason.MIXED_LIST),
        # a list of equations (no solved forms) claims all its roots: no "gained" move
        ("x^2 = 4", "x - 2 = 0, x + 2 = 0", CORRECT, None),
        ("x^2 = 4", "x - 2 = 0, x + 3 = 0", INCORRECT, Reason.EXTRA_ROOT),
        # a single equation may gain roots
        ("x^2 = 4", "x^4 = 16", INCONCLUSIVE, Reason.COMPLEX_ROOTS_DIFFER),
    ],
)
def test_lists_are_final_answers_or_equation_lists_never_mixed(problem, step, verdict, reason):
    assert vr(SO, problem, step) == (verdict, reason)


# -- 4. the complex check is for polynomial equations only ----------------------------------------
@pytest.mark.parametrize(
    ("problem", "step"),
    [
        ("2^{x} = 16", "2^x = 2^4"),
        ("2x = 5", r"2x = \ln e^5"),
        ("x + 1 = 3", "x = 2"),
        ("e^{2x} - 3e^x + 2 = 0", r"(e^x - 1)(e^x - 2) = 0"),
        ("5e^{x} = 20", "e^x = 4"),
        ("e^{x} = 4", "x = \\ln 4"),
        ("|2x-1| = 5", r"2x - 1 = \pm 5"),
        ("|x| = 2", "x^2 = 4"),
        (r"\ln(x) = 3", r"x = e^3"),
    ],
)
def test_non_polynomial_equations_are_decided_by_the_real_sets(problem, step):
    assert vr(SO, problem, step) == (CORRECT, None)


def test_two_empty_real_sets_prove_nothing_when_the_complex_check_does_not_apply():
    assert vr(SO, "e^x = -1", "e^x = -2") == (INCONCLUSIVE, Reason.UNDECIDABLE)
    # ...but for polynomial equations the complex sets still decide
    assert vr(SO, "x^2 + 4 = 0", "x^2 = -4") == (CORRECT, None)
    assert vr(SO, "x^2 + 4 = 0", "x^2 = -5") == (INCONCLUSIVE, Reason.COMPLEX_ROOTS_DIFFER)


# -- 5. OCR vocabulary ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "step",
    [
        r"f^{\prime}(x) = 3x^2",
        r"f^\prime(x) = 3x^2",
        r"y^\prime = 3x^2",
        r"(x^3)^{\prime}",
        r"(x^3)^\prime = 3x^2",
        r"\frac{\mathrm{d}y}{\mathrm{d}x} = 3x^2",
        r"\frac{\mathrm{d}}{\mathrm{d}x}\left(x^3\right) = 3x^2",
        r"\therefore 3x^2",
        r"\therefore f'(x) = 3x^2",
    ],
)
def test_ocr_prime_and_roman_d_spellings(step):
    assert vr(D, "x^3", step) == (CORRECT, None)


def test_double_prime_spellings_and_a_wrong_second_derivative():
    assert vr(D, "x^3", r"f^{\prime\prime}(x) = 6x") == (CORRECT, None)
    assert vr(D, "x^3", r"f^{\prime\prime}(x) = 3x^2")[0] is INCORRECT
    assert vr(S, "6", r"(x^3)^{\prime\prime}")[0] is INCORRECT  # (x^3)'' = 6x


def test_lowercase_c_and_roman_c_are_the_integration_constant_only_when_integrating():
    for step in ["x^2 + c", r"x^2 + \mathrm{C}", r"\therefore x^2 + c"]:
        assert vr(INT, "2x", step) == (CORRECT, None), step
    assert vr(INT, "2c", "c^2", "c") == (CORRECT, None)  # c is the variable here
    assert vr(INT, "2c", "c^2 + c", "c")[0] is INCORRECT
    assert vr(S, "x", "x + c")[0] is UNPARSEABLE  # unknown symbol outside integrate


def test_integration_marker_in_roman_d():
    assert vr(INT, r"x^2\,\mathrm{d}x", r"\frac{x^3}{3} + C") == (CORRECT, None)


@pytest.mark.parametrize(
    "step", ["x = 2; x = -2", "x = 2; -2", "x_1 = 2, x_2 = -2", "x_{1} = 2; x_{2} = -2"]
)
def test_semicolons_and_indexed_variables_in_solve_lists(step):
    assert vr(SO, "x^2 = 4", step) == (CORRECT, None)


def test_indexed_variables_only_on_the_left_of_solved_forms_in_a_list():
    assert vr(SO, "x^2 = 4", "x_1 = 2, x_2 = 3")[0] is INCORRECT
    assert vr(SO, "x^2 = 4", "x_1 = 2")[0] is UNPARSEABLE  # not a list
    assert vr(SO, "x^2 = 4", "2 = x_1, 2 = x_2")[0] is UNPARSEABLE
    assert vr(S, "x", "x_1")[0] is UNPARSEABLE
    assert vr(S, "x", r"x + \therefore x")[0] is UNPARSEABLE  # \therefore only starts a statement


# -- 6. reader rows ---------------------------------------------------------------------------
CTX = ReadContext("x", letters=frozenset("xy"), allow_derivatives=True)


def reads(text: str) -> bool:
    try:
        read_expression(tokenize(text), CTX)
    except ParseFailure:
        return False
    return True


@pytest.mark.parametrize(
    ("text", "accepted"),
    [
        ("2|x|", True),  # R4: exactly two plain bars pair unambiguously
        ("x|x|", True),
        (r"\frac{1}{x|\ln x|}", True),
        ("2|x||y|", False),  # four plain bars: a juxtaposed opening bar is ambiguous
        ("x|y||x|", False),
        ("|x||y|", True),
    ],
)
def test_two_plain_bars_allow_a_juxtaposed_opening_bar(text, accepted):
    assert reads(text) is accepted


def test_a_problem_with_a_bar_after_an_operand_can_be_posed():
    assert vr(D, "x|x|", "2|x|") == (CORRECT, None)
    assert vr(S, r"\frac{1}{x|\ln x|}", r"\frac{1}{x|\ln x|}") == (CORRECT, None)


@pytest.mark.parametrize(
    ("text", "accepted"),
    [
        (r"\sin xy", True),
        (r"\sin x y", False),  # a plain space inside a letter run
        (r"\sin x x", False),
        (r"\sin 2 x", True),  # a coefficient then a space is fine
        (r"\cos 2 x", True),
        (r"\sin \pi x", True),
        (r"\sin x \, y", True),  # a spacing command ENDS the run: sin(x) * y
        (r"\sin x y z", False),
    ],
)
def test_function_argument_run_may_not_span_a_space_between_letters(text, accepted):
    assert reads(text) is accepted


@pytest.mark.parametrize(
    ("text", "accepted"),
    [
        ("x(x+1)'", False),
        ("2(x+1)'", True),  # (c u)' = c u'
        ("y(x+1)'", False),
        (r"x\cdot(x+1)'", True),
        ("(x+1)'", True),
        (r"\sin x (e^x)'", True),  # after a function application: the product rule
        (r"(x^2)'e^x + x^2(e^x)'", True),  # two primed factors: product-rule shape
        ("x(x+1)' + (x)'", True),
    ],
)
def test_a_prime_directly_after_a_coefficient_is_ambiguous(text, accepted):
    assert reads(text) is accepted


@pytest.mark.parametrize(
    "text", [r"\sin^{-2} x", r"\cos^{-3}x", r"\tan^{0}x", r"\ln^{-2}x", r"\sin^{1/2}x"]
)
def test_only_positive_integer_powers_and_minus_one_on_functions(text):
    assert not reads(text)


@pytest.mark.parametrize("text", [r"\sin^2 x", r"\sin^{3}(x)", r"\sin^{-1} x", r"\cos^{-1}(x)"])
def test_the_allowed_function_powers(text):
    assert reads(text)


def test_odd_denominator_powers_of_negative_numbers_are_real_roots():
    context = ReadContext("x")
    assert read_expression(tokenize("(-8)^{1/3}"), context).expr == -2
    assert read_expression(tokenize("(-8)^{2/3}"), context).expr == 4
    assert read_expression(tokenize(r"\sqrt[3]{-8}"), context).expr == -2
    assert not read_expression(tokenize("(-16)^{1/4}"), context).expr.is_real
    assert vr(SO, "x^3 = -8", "x = (-8)^{1/3}") == (CORRECT, None)
    assert vr(SO, "x^2 = 4", r"x = 2, x = (-16)^{1/4}") == (INCORRECT, Reason.NOT_REAL)


# -- 7. smaller items ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("problem", "step", "verdict", "reason"),
    [
        (r"\log x + \log(x-3) = 1", "x = 5", CORRECT, None),
        (r"\log x + \log(x-3) = 1", "x = -2", INCORRECT, Reason.EXTRANEOUS_ROOT),
        (r"\log_2 x + \log_2(x-3) = 2", "x = 4", CORRECT, None),
        (r"\log_2 x + \log_2(x-3) = 2", "x = -1", INCORRECT, Reason.EXTRANEOUS_ROOT),
        (r"\log_3(x) + \log_3(x+6) = 3", "x = 3", CORRECT, None),
    ],
)
def test_logs_are_combined_under_the_domains_positivity(problem, step, verdict, reason):
    assert vr(SO, problem, step) == (verdict, reason)


# -- reviewer corpora (all correct unless noted) ---------------------------------------------
BY_DESIGN = {
    # sets are not notation we read
    (r"x^2 - 5x + 6 = 0", r"x \in\{2,3\}"): (UNPARSEABLE, Reason.UNSUPPORTED_NOTATION),
    # squaring: a valid move, check the candidates at the end
    (r"\sqrt{x+2} = x", r"x+2=x^{2}"): (INCONCLUSIVE, Reason.GAINED_ROOTS),
}
CORPUS_DIR = Path(__file__).parent / "corpora"
CORPUS = [
    *runpy.run_path(str(CORPUS_DIR / "corpus_a.py"))["CORPUS"],
    *runpy.run_path(str(CORPUS_DIR / "corpus_b.py"))["CORPUS"],
]


@pytest.mark.parametrize(("kind", "problem", "step"), CORPUS)
def test_reviewer_corpus_realistic_correct_steps(kind, problem, step):
    found = check_steps(Problem(ProblemKind(kind), problem), [step]).steps[0]
    expected = BY_DESIGN.get((problem, step), (CORRECT, None))
    assert (found.verdict, found.reason) == expected, found.detail


# -- round 6 ------------------------------------------------------------------------------------
def test_mixed_finite_and_periodic_exclusions_are_split_and_checked_exactly():
    """The excluded set is a Union: {1} (finite, exact) plus cos x = 0 (periodic, sampled)."""
    for problem, step in [
        (r"\tan x", r"\frac{(x-1)\sin x}{(x-1)\cos x}"),
        (r"\frac{1}{\cos x}", r"\frac{x^2+x}{(x^2+x)\cos x}"),
        (r"\frac{\sqrt{1-x}}{\cos x}", r"\frac{\sqrt{1-x}(x+5)}{(x+5)\cos x}"),
        (r"\tan x", r"\frac{x\sin x}{x\cos x}"),
    ]:
        assert vr(S, problem, step) == (INCONCLUSIVE, Reason.DOMAIN_DIFFERS), step
    # the extra excluded point lies OUTSIDE the reference domain (x = 5 > 1): no gap
    assert vr(S, r"\frac{\sqrt{1-x}}{\cos x}", r"\frac{\sqrt{1-x}(x-5)}{(x-5)\cos x}") == (
        CORRECT,
        None,
    )
    # cos(x/3) = 0 only at 3pi/2 + 3 pi k, all of which are already excluded by tan x
    assert vr(S, r"\tan x", r"\frac{\sin x}{\cos x}\cdot\frac{\cos(x/3)}{\cos(x/3)}")[0] is CORRECT
    assert vr(D, r"\tan x", r"\frac{x-2}{(x-2)\cos^2 x}") == (INCONCLUSIVE, Reason.DOMAIN_DIFFERS)
    assert vr(D, r"\tan x", r"\sec^2 x") == (CORRECT, None)


def test_the_reference_domain_is_computed_before_the_sign_rewrite():
    # d/dx x|x| = 2|x| exists at 0; a step that is undefined there has lost a point
    assert vr(D, r"x|x|", r"\frac{2x^2}{|x|}") == (INCONCLUSIVE, Reason.DOMAIN_DIFFERS)
    assert vr(D, r"x|x|", r"2|x|") == (CORRECT, None)
    # d/dx |x| = sign(x) really is undefined at 0, so x/|x| matches it exactly
    assert vr(D, r"|x|", r"\frac{x}{|x|}") == (CORRECT, None)
    assert vr(D, r"|x|", r"\frac{|x|}{x}") == (CORRECT, None)


def test_a_numeric_coefficient_before_a_single_primed_group_is_fine():
    assert reads("4(x^3)'") and reads(r"5(x^3)^{\prime}") and reads("2(x^3)''")
    assert vr(D, "4x^3", "4(x^3)'") == (CORRECT, None)  # (4u)' = 4u'
    assert vr(D, "4x^3", r"4(x^3)^{\prime}") == (CORRECT, None)
    assert not reads("x(x^3)'") and not reads("(x+1)(x^3)'") and not reads("y(x^3)'")


@pytest.mark.parametrize(
    ("step", "verdict"),
    [
        (r"\frac{d^2y}{dx^2} = 12x^2", CORRECT),
        (r"\frac{\mathrm{d}^{2}y}{\mathrm{d}x^{2}} = 12x^2", CORRECT),
        (r"\frac{d^2}{dx^2} = 12x^2", CORRECT),
        (r"\frac{d^3y}{dx^3} = 24x", CORRECT),
        (r"\frac{d^4 y}{dx^4} = 24", CORRECT),
        (r"\frac{\mathrm{d}^{4}}{\mathrm{d}x^{4}} = 24", CORRECT),
        ("f'''(x) = 24x", CORRECT),
        ("f''''(x) = 24", CORRECT),
        (r"f^{\prime\prime\prime}(x) = 24x", CORRECT),
        ("f^{(3)}(x) = 24x", CORRECT),
        ("y^{(4)} = 24", CORRECT),
        ("f^{(2)}(x) = 12x^2", CORRECT),
        ("f^{(2)}(x) = 24x", INCORRECT),
        ("f'''(x) = 12x^2", INCORRECT),
    ],
)
def test_higher_derivative_labels(step, verdict):
    assert vr(D, "x^4", step)[0] is verdict


def test_unsupported_derivative_notation_has_the_right_reason():
    assert vr(D, "x^4", r"\frac{d^2y}{dx^3} = 1")[0] is UNPARSEABLE
    assert vr(D, "x^4", r"\frac{d^9y}{dx^9} = 0") == (UNPARSEABLE, Reason.TOO_COMPLEX)
    assert vr(S, "x", "x + d") == (UNPARSEABLE, Reason.UNSUPPORTED_NOTATION)
    assert vr(S, "x", "x + i") == (UNPARSEABLE, Reason.UNSUPPORTED_NOTATION)
    assert vr(D, "x^2", "e = 2x") == (UNPARSEABLE, Reason.UNSUPPORTED_NOTATION)
    found = check_steps(Problem(S, "x"), ["f''(x) = x"]).steps[0]
    assert found.reason is Reason.UNSUPPORTED_NOTATION
    assert "only makes sense when differentiating" in found.detail


# -- round-6 reviewer corpora (category, kind, problem, step) -------------------------------------
KINDS = {"S": S, "E": ProblemKind.EQUIVALENT, "V": SO, "D": D, "I": INT}
ROUND6_BY_DESIGN = {
    (r"\tan x + \cot x", r"\sec x \csc x"): (INCONCLUSIVE, Reason.UNPROVEN),
    (r"\sqrt{x+3} = x - 3", r"x + 3 = (x-3)^2"): (INCONCLUSIVE, Reason.GAINED_ROOTS),
    (r"\sqrt{x+3} = x - 3", r"x^2 - 7x + 6 = 0"): (INCONCLUSIVE, Reason.GAINED_ROOTS),
    (r"\ln x + \ln(x - 1) = \ln 6", r"x(x-1) = 6"): (INCONCLUSIVE, Reason.GAINED_ROOTS),
}
ROUND6 = [
    *runpy.run_path(str(CORPUS_DIR / "corpus_c.py"))["CORPUS"],
    *runpy.run_path(str(CORPUS_DIR / "corpus_d.py"))["CORPUS"],
]


@pytest.mark.parametrize(("category", "kind", "problem", "step"), ROUND6)
def test_round6_corpus_realistic_correct_steps(category, kind, problem, step):
    found = check_steps(Problem(KINDS[kind], problem), [step]).steps[0]
    expected = ROUND6_BY_DESIGN.get((problem, step), (CORRECT, None))
    assert (found.verdict, found.reason) == expected, found.detail
