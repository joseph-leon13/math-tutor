"""Round-4 review: the REAL domain is enforced (conditions recorded by the reader at
construction time, before SymPy's auto-simplification can cancel them), plus the new ambiguity
rows, integrate labels and the not-an-equation rule."""

import ast
from pathlib import Path

import pytest
import sympy as sp

import notebook_tutor
from notebook_tutor.verifier import InvalidProblemError, Problem, ProblemKind, Verdict, check_steps
from notebook_tutor.verifier.latex import (
    Emptiness,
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


# -- A. the domain chokepoint -----------------------------------------------------------------
@pytest.mark.parametrize(
    ("problem", "step", "verdict", "reason"),
    [
        # finding 1: logarithms
        (r"\ln x + \ln(x-2) = \ln 3", "x = 3", CORRECT, None),
        (r"\ln x + \ln(x-2) = \ln 3", "x = 3, x = -1", INCORRECT, Reason.EXTRANEOUS_ROOT),
        (r"\ln x + \ln(x-2) = \ln 3", "x = -1", INCORRECT, Reason.EXTRANEOUS_ROOT),
        (r"\ln x + \ln(x-2) = \ln 3", r"x = \pm 3", INCORRECT, Reason.EXTRANEOUS_ROOT),
        (r"\ln(x-5) = \ln(2x-3)", r"\text{no solution}", CORRECT, None),
        (r"\ln(x-5) = \ln(2x-3)", "x = -2", INCORRECT, Reason.EXTRANEOUS_ROOT),
        (r"\ln x - \ln(x-1) = \ln 2", "x = 2", CORRECT, None),
        # finding 2: removed singularities (SymPy cancels the 1/(x-1) terms)
        (r"x + \frac{1}{x-1} = 1 + \frac{1}{x-1}", "x = 1", INCORRECT, Reason.EXTRANEOUS_ROOT),
        (r"x + \frac{1}{x-1} = 1 + \frac{1}{x-1}", r"\text{no solution}", CORRECT, None),
        (r"\frac{x}{x-1} = \frac{1}{x-1}", "x = 1", INCORRECT, Reason.EXTRANEOUS_ROOT),
        (r"\frac{x}{x-1} = \frac{1}{x-1}", r"\text{no solution}", CORRECT, None),
        (r"\frac{x^2-1}{x-1} = 0", "x = -1", CORRECT, None),
        (r"\frac{x^2-1}{x-1} = 0", r"x = \pm 1", INCORRECT, Reason.EXTRANEOUS_ROOT),
        (r"\frac{x}{x} + x = 3", "x = 2", CORRECT, None),
        # square roots and their domain
        (r"\sqrt{x}\sqrt{x-3} = 2", "x = 4", CORRECT, None),
        (r"\sqrt{x}\sqrt{x-3} = 2", "x = -1", INCORRECT, Reason.EXTRANEOUS_ROOT),
        (r"(\sqrt{x})^{2} = -4", "x = -4", INCORRECT, Reason.EXTRANEOUS_ROOT),
        (r"(\sqrt{x})^{2} = -4", r"\text{no solution}", CORRECT, None),
        (r"\sqrt{x-5} = \sqrt{2x-3}", r"\text{no solution}", CORRECT, None),
        # inside the domain but not a root is a plain extra root
        (r"\sqrt{x} = x - 2", "x = 4", CORRECT, None),
        (r"\sqrt{x} = x - 2", "x = 1", INCORRECT, Reason.EXTRA_ROOT),
        (r"\sqrt{x} = x - 2", "x = 1, x = 4", INCORRECT, Reason.EXTRA_ROOT),
    ],
)
def test_solve_roots_live_inside_the_equations_own_domain(problem, step, verdict, reason):
    assert vr(SO, problem, step) == (verdict, reason)


@pytest.mark.parametrize(
    ("problem", "step", "verdict", "reason"),
    [
        # squaring: a valid move that gains roots -> inconclusive, never incorrect
        (r"\sqrt{x} = x - 2", "x = (x-2)^{2}", INCONCLUSIVE, Reason.GAINED_ROOTS),
        (r"\sqrt{x} = x - 2", "x^2 - 5x + 4 = 0", INCONCLUSIVE, Reason.GAINED_ROOTS),
        (r"\sqrt{x+2} = -x", "x + 2 = x^2", INCONCLUSIVE, Reason.GAINED_ROOTS),
        # clearing denominators
        (r"\frac{x^2-1}{x-1} = 2", "x + 1 = 2", INCONCLUSIVE, Reason.GAINED_ROOTS),
        (r"\frac{x^2-1}{x-1} = 0", "x^2 - 1 = 0", INCONCLUSIVE, Reason.GAINED_ROOTS),
        (r"\frac{1}{x} = 1", "x(x-1) = 0", INCONCLUSIVE, Reason.GAINED_ROOTS),
        # combining logs: the product form gained the negative root
        (r"\ln x + \ln(x-2) = \ln 3", r"\ln(x(x-2)) = \ln 3", INCONCLUSIVE, Reason.GAINED_ROOTS),
        (r"2\ln x = \ln 9", r"\ln(x^2) = \ln 9", INCONCLUSIVE, Reason.GAINED_ROOTS),
        # same restricted set: equivalent
        (r"\frac{x^2-1}{x-1} = 0", "x + 1 = 0", CORRECT, None),
        (r"x^2 = 4", "(x-2)(x+2) = 0", CORRECT, None),
        # lost roots
        (r"x^2 = x", r"\frac{x^2}{x} = 1", INCORRECT, Reason.LOST_ROOT),
        (r"x^2 = 4", "x - 2 = 0", INCORRECT, Reason.LOST_ROOT),
        (r"\ln(x^2) = 0", r"2\ln x = 0", INCORRECT, Reason.LOST_ROOT),
        # lost one root and gained another
        (r"x^2 = 4", "x^2 = 2x", INCORRECT, Reason.NOT_EQUIVALENT),
    ],
)
def test_equation_steps_compare_restricted_real_sets(problem, step, verdict, reason):
    assert vr(SO, problem, step) == (verdict, reason)


def test_a_step_written_x_over_x_is_still_an_equation_not_a_solved_form():
    # SymPy simplifies x^2/x to x; the reader knows the step was NOT written `x = ...`
    assert vr(SO, "x^2 = x", r"\frac{x^2}{x} = 1") == (INCORRECT, Reason.LOST_ROOT)


def test_unsolvable_problem_gets_an_honest_message():
    with pytest.raises(InvalidProblemError, match="could not enumerate"):
        check_steps(Problem(SO, r"e^x = x^2"), ["x = 1"])


@pytest.mark.parametrize(
    ("integrand", "step", "verdict", "reason"),
    [
        (r"\frac{2x}{x^2+1}", r"\ln(x^2+1)", CORRECT, None),
        (r"\frac{2x}{x^2+1}", r"\ln(-x^2-1)", INCORRECT, Reason.EMPTY_DOMAIN),
        (r"\frac{2x}{x^2+1}", r"\ln(-x^2-1) + C", INCORRECT, Reason.EMPTY_DOMAIN),
        (r"\frac{1}{x}", r"\ln(-x^2)/2", INCORRECT, Reason.EMPTY_DOMAIN),
        (r"\frac{1}{x}", r"\ln|x|", CORRECT, None),
        (r"\frac{1}{x}", r"\ln x", CORRECT, None),
        (r"\frac{1}{x}", r"\ln(-x)", CORRECT, None),
        ("2x", r"x^2 + \ln(-1)", INCORRECT, Reason.NOT_REAL),
        ("2x", r"x^2 + \sqrt{-4}", INCORRECT, Reason.NOT_REAL),
        ("2x", r"x^2 + \sqrt{-x^2-1} - \sqrt{-x^2-1}", INCORRECT, Reason.EMPTY_DOMAIN),
        (r"\tan x", r"-\ln|\cos x|", CORRECT, None),
        (r"\tan x", r"\ln|\sec x|", CORRECT, None),
        (r"\tan x", r"-\ln(\cos x)", CORRECT, None),
        (r"\frac{1}{2\sqrt{x}}", r"\sqrt{x}", CORRECT, None),
        (r"\frac{1}{2\sqrt{x}}", r"-\sqrt{-x}", INCORRECT, Reason.EMPTY_DOMAIN),
        (r"\frac{1}{\sqrt{1-x^2}}", r"\arcsin x", CORRECT, None),
        (r"\frac{1}{\sqrt{1-x^2}}", r"\arcsin(x+5)", INCORRECT, Reason.EMPTY_DOMAIN),
    ],
)
def test_antiderivatives_need_a_real_domain_where_the_integrand_lives(
    integrand, step, verdict, reason
):
    assert vr(INT, integrand, step) == (verdict, reason)


@pytest.mark.parametrize(
    ("problem", "step", "verdict", "reason"),
    [
        (r"\frac{x^2-1}{x-1}", "x+1", CORRECT, None),  # the step extends the domain
        ("x", r"\frac{x^2}{x}", INCONCLUSIVE, Reason.DOMAIN_DIFFERS),  # it shrinks it
        (r"\ln(x^2)", r"2\ln x", INCONCLUSIVE, Reason.DOMAIN_DIFFERS),
        (r"\ln(xy)", r"\ln x + \ln y", INCONCLUSIVE, Reason.DOMAIN_DIFFERS),
        (r"\sqrt{xy}", r"\sqrt{x}\sqrt{y}", INCONCLUSIVE, Reason.DOMAIN_DIFFERS),
        (r"\frac{x}{x}", "1", CORRECT, None),
        (r"\sqrt{x}\sqrt{x}", "x", CORRECT, None),
        (r"\ln(-x^2-1)", r"\ln(x^2+1) + \ln(-1)", INCORRECT, Reason.NOT_REAL),
        ("x", r"x + \ln(-1)", INCORRECT, Reason.NOT_REAL),
    ],
)
def test_simplify_caps_the_verdict_when_the_steps_domain_is_smaller(problem, step, verdict, reason):
    assert vr(S, problem, step) == (verdict, reason)


def test_differentiate_uses_the_functions_domain():
    assert vr(D, r"\ln x", r"\frac{1}{x}") == (CORRECT, None)
    assert vr(D, r"\sqrt{x}", r"\frac{1}{2\sqrt{x}}") == (CORRECT, None)
    # the step's domain must match the derivative's EXACTLY, isolated points included
    assert vr(D, r"x", r"\frac{x}{x}") == (INCONCLUSIVE, Reason.DOMAIN_DIFFERS)
    assert vr(D, r"x^2", r"2\sqrt{x}^{2}") == (INCONCLUSIVE, Reason.DOMAIN_DIFFERS)


# The invariant: a `correct` verdict is NEVER given for a value or antiderivative that lies
# outside its own domain. A corpus, not a proof: add the next excluded-point trap here.
EXCLUDED_ROOTS = [
    (r"\ln x + \ln(x-2) = \ln 3", "-1"),
    (r"\ln(x-5) = \ln(2x-3)", "-2"),
    (r"x + \frac{1}{x-1} = 1 + \frac{1}{x-1}", "1"),
    (r"\frac{x}{x-1} - \frac{1}{x-1} = 0", "1"),
    (r"\frac{x^2-1}{x-1} = 2", "1"),
    (r"\frac{(x-2)(x+3)}{x-2} = 5", "2"),
    (r"\frac{x(x-1)}{x-1} = 1", "1"),
    (r"\sqrt{x}\sqrt{x-3} = 2", "-1"),
    (r"\sqrt{x-5} = \sqrt{2x-3}", "-2"),
    (r"(\sqrt{x})^{2} = -4", "-4"),
    (r"\frac{1}{x} + \frac{1}{x} = \frac{2}{x} + x", "0"),
    (r"\ln x = 0", "-1"),
    (r"2\ln x = \ln 9", "-3"),
]
NOWHERE_REAL_ANTIDERIVATIVES = [
    (r"\frac{2x}{x^2+1}", r"\ln(-x^2-1)"),
    (r"\frac{2x}{x^2+1}", r"-\ln(\frac{1}{-x^2-1})"),
    (r"\frac{2x-1}{x^2-x+1}", r"\ln(x-x^2-1)"),
    (r"\frac{1}{x}", r"\ln(-x^2)/2"),
    ("2x", r"x^2 + \ln(-1)"),
    ("2x", r"x^2 + \sqrt{-4}"),
    ("2x", r"x^2 + \sqrt{-x^2-1} - \sqrt{-x^2-1}"),
    (r"\frac{1}{2\sqrt{x}}", r"-\sqrt{-x}"),
    (r"\frac{1}{2\sqrt{x}}", r"\sqrt{x} + \sqrt{-x}"),
]


@pytest.mark.parametrize(("problem", "value"), EXCLUDED_ROOTS)
def test_invariant_no_correct_for_a_value_outside_the_problem_domain(problem, value):
    for step in (
        f"x = {value}",
        f"x = {value}, x = {value}",
        f"x = {value} \\text{{ or }} x = {value}",
    ):
        assert vr(SO, problem, step)[0] is not CORRECT, step


@pytest.mark.parametrize(("integrand", "step"), NOWHERE_REAL_ANTIDERIVATIVES)
def test_invariant_no_correct_for_a_nowhere_real_antiderivative(integrand, step):
    for variant in (step, f"{step} + C", f"F(x) = {step}"):
        assert vr(INT, integrand, variant)[0] is not CORRECT, variant


def test_the_reader_is_the_only_producer_of_domains():
    """Only latex/domain.py and latex/reader.py may construct `Domain(...)`/`Condition(...)`:
    every verified expression therefore carries the conditions recorded while it was written."""
    root = Path(notebook_tutor.__file__).parent
    producers = {"domain.py", "reader.py"}
    for path in root.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Call):
                name = getattr(node.func, "id", getattr(node.func, "attr", ""))
                if name in {"Domain", "Condition"}:
                    assert path.name in producers and "latex" in path.parts, (path, name)


def test_reader_returns_the_expression_with_its_domain_before_simplification():
    context = ReadContext("x", letters=frozenset("x"))
    read = read_expression(tokenize(r"\frac{x}{x}"), context)
    assert read.expr == 1  # SymPy cancelled it...
    assert any(c.expr == x for c in read.domain.conditions)  # ...but the condition x != 0 is kept
    assert read.domain.holds_exact({x: 0}) is False and read.domain.holds_exact({x: 2}) is True
    sqrt_read = read_expression(tokenize(r"\sqrt{x}^2"), context)
    assert sqrt_read.domain.holds_exact({x: -1}) is False
    assert read_expression(tokenize(r"\ln(x-2)"), context).domain.holds_exact({x: 2}) is False
    assert read_expression(tokenize(r"\arcsin x"), context).domain.holds_exact({x: 2}) is False
    assert read_expression(tokenize(r"\tan x"), context).domain.holds_exact({x: sp.pi / 2}) is False
    assert read_expression(tokenize(r"x^{-1}"), context).domain.holds_exact({x: 0}) is False
    assert read_expression(tokenize(r"\log_2 x"), context).domain.holds_exact({x: 1}) is True
    assert read_expression(tokenize(r"\log_x 2"), context).domain.holds_exact({x: 1}) is False


def test_domain_emptiness_questions():
    context = ReadContext("x", letters=frozenset("x"))
    assert read_expression(tokenize(r"\ln(x)"), context).domain.emptiness(x) is Emptiness.NONEMPTY
    assert read_expression(tokenize(r"\ln(-x^2)"), context).domain.emptiness(x) is Emptiness.EMPTY
    assert read_expression(tokenize(r"\sqrt{-x^2}"), context).domain.emptiness(x) is Emptiness.EMPTY
    assert read_expression(tokenize(r"\ln(-1)"), context).domain.constant_failure()


# -- B. reader ambiguity rows ----------------------------------------------------------------
@pytest.mark.parametrize(
    "text",
    [
        r"\cos 2\sqrt{x}",  # numeric-only run followed by a factor
        r"\ln 2(x+1)",
        r"\sin 2\pi \sqrt{x}",
        r"\cos\frac12 x",  # single-factor argument followed by a factor
        r"\sin e x",
        r"\sin e^x x",
        r"\ln|x| x",
        r"\sin\sqrt{x} x",
    ],
)
def test_row_function_argument_must_be_parenthesised_when_it_could_swallow_more(text):
    context = ReadContext("x", letters=frozenset("xy"))
    with pytest.raises(ParseFailure) as error:
        read_expression(tokenize(text), context)
    assert error.value.reason is Reason.AMBIGUOUS_NOTATION


@pytest.mark.parametrize(
    "text",
    [r"\sin x e^x", r"\sin 2x", r"\cos 2", r"\ln 2 + 1", r"\ln|x| + 1", r"\sin e^x", r"\sin(2)x",
     r"\cos(2\sqrt{x})", r"\ln(2(x+1))", r"\sin 2 \cdot x", r"\ln|x|"],
)  # fmt: skip
def test_row_function_argument_accepted_forms(text):
    read_expression(tokenize(text), ReadContext("x", letters=frozenset("xy")))


@pytest.mark.parametrize(
    ("text", "accepted"),
    [
        (r"\frac{d}{dx}x^2 \cdot x", False),
        (r"\frac{d}{dx}x^2 + 3x", False),
        (r"\frac{d}{dx}x^2 - 1", False),
        (r"\frac{d}{dx}x^2 / 2", False),
        (r"\frac{d}{dx}x^2 y", False),
        (r"\frac{d}{dx}x^2 \sin x", False),
        (r"\frac{d}{dx}\sin x + 1", False),
        (r"\frac{d}{dx}x^2", True),
        (r"(\frac{d}{dx}x^2)", True),
        (r"|\frac{d}{dx}x^2|", True),
        (r"\frac{d}{dx}(x^2) + 3x", True),
        (r"\frac{d}{dx}(x^2) \cdot x", True),
        (r"\sin(\frac{d}{dx}x)", True),
    ],
)
def test_row_derivative_operator_continuation(text, accepted):
    context = ReadContext("x", letters=frozenset("xy"), allow_derivatives=True)
    if accepted:
        read_expression(tokenize(text), context)
    else:
        with pytest.raises(ParseFailure) as error:
            read_expression(tokenize(text), context)
        assert error.value.reason is Reason.AMBIGUOUS_NOTATION


@pytest.mark.parametrize(
    ("text", "accepted"),
    [
        ("e^2x", False),  # base e, digit exponent, glued
        ("e^2(x+1)", False),
        ("e^2[x+1]", False),
        (r"e^2\sin x", False),
        (r"e^2\frac{x}{2}", False),
        ("e^23", False),
        ("e^xy", False),  # base e, letter exponent, glued letter / digit
        ("e^x2", False),
        ("e^x(x+1)", True),  # a letter exponent cannot be a coefficient
        (r"e^x\sin x", True),
        ("e^2 x", True),  # a gap, braces or an operator say product
        (r"e^2\,x", True),
        ("e^{2}x", True),
        ("e^{2x}", True),
        ("e^2\\cdot x", True),
        ("e^2 + x", True),
        ("e^x y", True),
        ("x^2y", True),  # every other base: TeX one-token rule, a product
        ("x^2(x+1)", True),
        ("x^2e^{3x}", True),
        ("(x-2)^2(x+2)", True),
        ("(x+1)^2y", True),
        ("2^3x", True),
        (r"y^2\sin x", True),
        (r"\sin^2x", True),
        (r"\log_2x", True),
    ],
)
def test_row_glued_unbraced_superscripts_only_reject_base_e(text, accepted):
    context = ReadContext("x", letters=frozenset("xy"))
    if accepted:
        read_expression(tokenize(text), context)
    else:
        with pytest.raises(ParseFailure) as error:
            read_expression(tokenize(text), context)
        assert error.value.reason is Reason.AMBIGUOUS_NOTATION


def test_other_base_glued_superscripts_read_as_products():
    context = ReadContext("x", letters=frozenset("xy"))
    y = sp.Symbol("y", real=True)
    assert read_expression(tokenize("x^2y"), context).expr == x**2 * y
    assert read_expression(tokenize("2^3x"), context).expr == 8 * x
    assert read_expression(tokenize("x^2e^{3x}"), context).expr == x**2 * sp.exp(3 * x)
    assert read_expression(tokenize("e^x(x+1)"), context).expr == sp.exp(x) * (x + 1)


def test_the_handoffs_chain_rule_acceptance_string_is_correct_unbraced():
    problem = r"x^2 e^{3x}"
    assert vr(D, problem, "2xe^{3x}+3x^2e^{3x}") == (CORRECT, None)
    assert vr(D, problem, "xe^{3x}(2+3x)") == (CORRECT, None)
    assert vr(D, problem, "2xe^{3x}+x^2e^{3x}") == (INCORRECT, Reason.NOT_EQUIVALENT)
    assert vr(D, "e^x(x+1)", "e^x(x+2)") == (CORRECT, None)


# -- C. labels on integrate -------------------------------------------------------------------
@pytest.mark.parametrize(
    ("step", "verdict"),
    [
        ("f(x) = x^2", CORRECT),  # lowercase: restates the integrand
        ("f(x) = \\frac{x^3}{3}", INCORRECT),
        ("y = x^2", CORRECT),
        ("F(x) = \\frac{x^3}{3}", CORRECT),  # uppercase: an antiderivative
        ("F(x) = \\frac{x^3}{3} + C", CORRECT),
        ("F(x) = x^2", INCORRECT),
        ("G = \\frac{x^3}{3}", CORRECT),
        ("\\frac{x^3}{3} + C", CORRECT),  # no label: an antiderivative
        ("x^2", INCORRECT),
    ],
)
def test_integrate_labels_lowercase_integrand_uppercase_antiderivative(step, verdict):
    assert vr(INT, "x^2", step)[0] is verdict


# -- D. bare expressions in solve -------------------------------------------------------------
@pytest.mark.parametrize("step", ["2", "x^2 - 4", "x + 1", "2x"])
def test_a_bare_expression_in_solve_is_not_an_equation(step):
    assert vr(SO, "x^2 = 4", step) == (UNPARSEABLE, Reason.NOT_AN_EQUATION)


def test_bare_values_inside_a_list_are_still_claims():
    assert vr(SO, "x^2 = 4", "x = 2, -2") == (CORRECT, None)
    assert vr(SO, "x^2 = 4", "x = 3, 7") == (INCORRECT, Reason.EXTRA_ROOT)
