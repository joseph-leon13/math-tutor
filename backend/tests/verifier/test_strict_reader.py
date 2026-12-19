"""The strict LaTeX reader: realistic OCR forms must read, ambiguous or foreign input must not.

Every case from the two independent reviews is a regression test here, with the verdict a human
mathematician would give (or `unparseable` when the notation is outside the reader's subset).
"""

import pytest

from notebook_tutor.verifier import (
    InvalidProblemError,
    Problem,
    ProblemKind,
    Verdict,
    check_steps,
)

D, S, SO, INT = (
    ProblemKind.DIFFERENTIATE,
    ProblemKind.SIMPLIFY,
    ProblemKind.SOLVE,
    ProblemKind.INTEGRATE,
)
CORRECT, INCORRECT = Verdict.CORRECT, Verdict.INCORRECT
UNPARSEABLE, INCONCLUSIVE = Verdict.UNPARSEABLE, Verdict.INCONCLUSIVE


def verdict_of(kind, expression, step, variable="x"):
    return check_steps(Problem(kind, expression, variable), [step]).steps[0].verdict


@pytest.mark.parametrize(
    ("kind", "expression", "step"),
    [
        (S, r"\sin^2 x", r"(\sin x)^2"),
        (S, r"\sin^2 x", r"\sin(x)^2"),
        (S, r"\sin^2 x", r"\sin^{2}(x)"),
        (S, r"\sin(x^2)", r"\sin x^2"),  # unbraced argument is the whole run: sin(x^2)
        (S, r"x^{1/3}", r"\sqrt[3]{x}"),
        (S, r"x^{1/3}", r"\sqrt [3]{x}"),
        (S, r"|x|", r"\left|x\right|"),
        (S, r"|x|", r"\sqrt{x^2}"),
        (S, r"\frac{x}{2}", r"\frac12x"),
        (S, r"\frac{x}{2}", r"\frac12 x"),
        (S, r"\frac{x}{2}", r"\dfrac12 x"),
        (S, r"\frac{x}{2}", r"\tfrac{1}{2}x"),
        (S, "8x", "2^3x"),
        (S, "8x", "2^{3}x"),
        (S, r"x^2+x", "x(x+1)"),
        (S, r"x^2+x", r"x\left(x+1\right)"),
        (S, r"x^2+x", "x[x+1]"),
        (S, r"\sin x \cos x", r"\sin x\cos x"),
        (S, r"\sin(2x)", r"\sin 2x"),
        (S, "e^x", r"\exp(x)"),
        (S, "e^x", r"\exp x"),
        (S, "e^x", r"\mathrm{e}^{x}"),
        (S, "e x", "xe"),
        (S, "x^2", "x²"),
        (S, "x^2", "x·x"),
        (S, "x^2", "x×x"),
        (S, "x^2", "−(−x²)"),
        (S, "x", "x ÷ 1"),
        (S, r"\ln x^2", r"\ln(x^2)"),
        (S, "6x", "2x × 3"),
        (S, "6x", r"2\,x\cdot 3"),
        (S, r"3 \cdot 2 x", r"6x"),
        (S, "100", r"10^2"),
        (S, "2", r"\log 100"),
        (S, "2", r"\log_{10}100"),
        (S, "3", r"\log_2 8"),
        (S, "0", r"\sin(\pi)"),
        (S, "0", r"\sin \pi"),
        (S, "0", r"\cos(\pi) + 1"),
        (S, "-1", "\\cos π"),
        (S, "1", r"\cos(2\pi)"),
        (S, r"\sin x", r"\sin\left(x\right)"),
        (S, "1/2", r"\frac{1}{2}"),
        (S, "x/2", "x / 2"),
        (S, r"\frac{x}{2}", "x/2"),
        (S, r"\frac{1}{x}", r"x^{-1}"),
        (S, "0.5x", r"\frac{x}{2}"),
        (S, "x", " x "),
        (S, "x", "x."),
        (S, r"\sin^{-1} x", r"\arcsin x"),
    ],
)
def test_realistic_forms_read_to_the_intended_meaning(kind, expression, step):
    assert verdict_of(kind, expression, step) is CORRECT


@pytest.mark.parametrize(
    ("kind", "expression", "step"),
    [
        (D, r"\sin x", r"\sin(x)'"),
        (D, r"\sin x", r"(\sin x)'"),
        (D, r"x^3", r"(x^3)'"),
        (S, r"2x^2", r"x\cdot(x^2)'"),
        (S, "2", r"(x^2)''"),
        (S, r"-\cos x", r"\cos(x)''"),
        (S, r"-\cos x", r"(\cos x)''"),
        (S, "2x", r"(x^2)'"),
        (S, r"2x\cos(x^2)", r"(\sin(x^2))'"),
        (S, r"\cos x", r"\frac{d}{dx}\sin x"),
        (S, r"2x", r"\frac{d}{dx}x^2"),
    ],
)
def test_primes_wrap_the_whole_group_or_function_application(kind, expression, step):
    assert verdict_of(kind, expression, step) is CORRECT


@pytest.mark.parametrize(
    "step", [r"\sin x'", "x'", "2x'", "x^2'", "''", "(x)'(x)'(", r"\sin^2(x)'"]
)
def test_primes_elsewhere_are_unparseable(step):
    assert verdict_of(D, "x^2", step) is UNPARSEABLE


@pytest.mark.parametrize(
    ("expression", "step"),
    [
        ("6x", "2x3"),
        ("6x", "2x 3"),
        ("23", "2 3"),
        ("23", r"2\,3"),
        ("23", r"2 \quad 3"),
        ("x^{23}", "x^2 3"),
        ("x^{23}", "x^23"),
        ("x", "x^2.5"),
        ("2x", "(x+1)2"),
        ("2x", r"\pi 2"),
        ("2000x", "2,000x"),
        ("x/2", "1/2 x"),
        ("x/2", r"x \div 2 x"),
        ("x/2", r"1 \div 2 x"),
        ("x", "x^{2}^{3}"),
        ("x", "x^2^3"),
        ("x", "x_1"),
    ],
)
def test_ambiguous_juxtaposition_is_unparseable(expression, step):
    assert verdict_of(S, expression, step) is UNPARSEABLE


@pytest.mark.parametrize(
    "step",
    [
        r"2x \- 7",
        r"2x \= 7",
        r"2x \/ 7",
        r"2x \* 7",
        r"2x \. 7",
        r"2x \vspace{3}",
        r"2x \hfil",
        r"\(2x\)",
        r"2x\vrule",
        r"2x \" 7",
        r"2x\mathit{}",
        r"2x \text{ cm}",
        r"2x \\ 3",
        r"2x \left",
        r"2x \big",
        r"\left.2x\right.",
        "2x # 3",
        "2x @",
        "2x ~ 3",
        "2x ? ",
        "2x & 3",
        r"2x \# 3",
        r"2x\%",
        "2x % comment",
        "2x\x00",
        r"2x \Rightarrow 2x",
        r"\Rightarrow 2x",
        r"2x \land 3",
        r"2x \in 3",
        r"x \in \{1,2\}",
        r"x \in (2, -2)",
        r"x \in [0, 1]",
        "x < 3",
        r"x \le 3",
        "x >= 3",
        r"\int 2x\,dx",
        r"\lim_{h \to 0} h",
        r"\sum_{k=1}^{3} k",
        r"\prod_{k=1}^{2} k",
        r"\operatorname{sgn}(x)",
        r"\infty",
        r"\frac{1}{0}",
        "2x ^",
        "2x _",
        "{x}",
        "x}",
        "(x",
        "x)",
        "[x)",
        "|x",
        "{" * 5 + "x" + "}" * 5,
    ],
)
def test_anything_outside_the_subset_is_unparseable(step):
    assert verdict_of(S, "2x", step) is UNPARSEABLE


def test_spacing_commands_are_whitespace_and_never_merge_tokens():
    assert verdict_of(S, "6x", r"2 \, x \; \cdot \! 3") is CORRECT
    assert verdict_of(S, "6x", r"6\ x") is CORRECT
    assert verdict_of(S, "xy", r"x\,y") is CORRECT
    assert verdict_of(S, "xy", r"x y") is CORRECT


@pytest.mark.parametrize("expression", ["g(x)", r"\in(1)", r"\foo(x)", "f(x)", "y", "2xf(x)", "z"])
def test_unknown_letters_and_functions_are_unparseable(expression):
    assert verdict_of(S, "x", expression) is UNPARSEABLE


def test_letters_of_the_problem_are_part_of_the_vocabulary():
    assert verdict_of(D, "x^2 y", "2xy") is CORRECT
    assert verdict_of(D, "x^2 y", "2x y") is CORRECT
    assert verdict_of(D, "x^2 y", "2x") is INCORRECT
    assert verdict_of(D, "x^2 y", "2xz") is UNPARSEABLE


def test_other_variable_names_work_and_foreign_letters_do_not():
    assert verdict_of(D, "t^2", "2t", "t") is CORRECT
    assert verdict_of(D, "t^2", "2x", "t") is UNPARSEABLE
    assert verdict_of(S, "t^2", "t \\cdot t", "t") is CORRECT


def test_reserved_letters_have_fixed_meanings():
    assert verdict_of(S, "x", "x + C") is UNPARSEABLE  # C only exists when integrating
    assert verdict_of(S, "x", "i x") is UNPARSEABLE
    assert verdict_of(D, "x^2", "e = 2x") is UNPARSEABLE
    assert verdict_of(INT, "2x", "C = x^2") is UNPARSEABLE
    for reserved in "eiCd":
        with pytest.raises(InvalidProblemError):
            check_steps(Problem(D, "2", reserved), ["0"])


def test_integration_constants():
    for step in ["x^2 + C", "x^2 + 5", r"x^2 + \pi", "x^2", "x^2 - C"]:
        assert verdict_of(INT, "2x", step) is CORRECT, step
    for step in ["x^2 + k", "x^2 + Cx", "x^3 + C"]:
        assert verdict_of(INT, "2x", step) in {UNPARSEABLE, INCORRECT}, step
    assert verdict_of(INT, "2x", "x^2 + c") is CORRECT  # lowercase c is the constant
    assert verdict_of(INT, "2c", "c^2", "c") is CORRECT  # ...unless it is the variable


class TestLogarithms:
    """Decision 1: \\log is base 10; \\log_b x = ln x / ln b, so differentiation sees the base."""

    def test_derivative_of_a_non_natural_base_includes_ln_b(self):
        assert verdict_of(D, r"\log_2 x", r"\frac{1}{x}") is INCORRECT
        assert verdict_of(D, r"\log_2 x", r"\frac{1}{x\ln 2}") is CORRECT
        assert verdict_of(D, r"\log_{10}(x^2+1)", r"\frac{2x}{(x^2+1)\ln 10}") is CORRECT
        assert verdict_of(D, r"\log x", r"\frac{1}{x\ln 10}") is CORRECT

    def test_integral_of_one_over_x_ln_2(self):
        assert verdict_of(INT, r"\frac{1}{x \ln 2}", r"\log_2 x") is CORRECT
        assert verdict_of(INT, r"\frac{1}{x}", r"\log_2 x") is INCORRECT

    def test_solving_with_a_base(self):
        assert verdict_of(SO, r"\log_2 x = 3", "x = 8") is CORRECT
        assert verdict_of(SO, r"\log_2 x = 3", "x = 3") is INCORRECT

    def test_lg_and_other_aliases_are_not_notation_we_read(self):
        assert verdict_of(S, "x", r"\lg x") is UNPARSEABLE


class TestSolveExactness:
    """Roots match only when exactly equal; numeric evaluation can only refute."""

    @pytest.mark.parametrize(
        "step",
        [
            r"x = 10^{400}",
            r"x = -10^{400}",
            r"x = 2^{2000}",
            r"x - 10^{400} = 0",
            r"x = \pm 2.000000001",
            r"x = 2.000000001, x = -2",
            r"x = \pm 2.00001",
            r"x = 3",
            r"x = e",
            r"x = 2e",
        ],
    )
    def test_near_misses_and_huge_literals_are_incorrect(self, step):
        assert verdict_of(SO, "x^2 = 4", step) is INCORRECT

    @pytest.mark.parametrize("step", [r"x = \pm 1.414213562", r"x = \pm 1.4142", "x = 1.5"])
    def test_decimal_approximations_of_an_irrational_root_are_not_correct(self, step):
        assert verdict_of(SO, "x^2 = 2", step) is INCORRECT

    def test_exact_roots_are_correct(self):
        assert verdict_of(SO, "x^2 = 2", r"x = \pm\sqrt{2}") is CORRECT
        assert verdict_of(SO, "x^2 = 2", r"x = \sqrt{2}, x = -\sqrt{2}") is CORRECT
        assert verdict_of(SO, "x^2 = 4", r"x = \pm 2") is CORRECT
        assert verdict_of(SO, "x^2 = 4", r"x = \pm\sqrt{4}") is CORRECT
        assert verdict_of(SO, "x^2 = 4", r"x = 2 \text{ or } x = -2") is CORRECT
        assert verdict_of(SO, "x^2 = 4", "x = 2, x = -2") is CORRECT
        assert verdict_of(SO, r"x^2 = \pi", r"x = \pm\sqrt{\pi}") is CORRECT

    def test_huge_literals_do_not_overflow_into_a_match(self):
        steps = [r"x = 10^{400}", r"x = 10^{308}", r"x = 10^{309}"]
        problem = Problem(SO, r"(x-1)(x-2)(x-3) = 0")
        verdicts = [s.verdict for s in check_steps(problem, steps).steps]
        assert verdicts == [INCORRECT] * 3

    def test_counterexample_overflow_is_dropped_not_crashed(self):
        step = check_steps(Problem(SO, "x^2 = 4"), ["x = 10^{400}"]).steps[0]
        assert step.verdict is INCORRECT and step.counterexample is None

    @pytest.mark.parametrize(
        "step",
        [
            r"x = 2 \land x = -2",
            r"x = 2 \text{ and } x = -2",
            r"x = \pm 2 \pm 0",
            r"x = \mp 2",
            r"x \in \{}",
            "x = 2, garbage",
            "x = 2, 2x)",
            "x=2,",
            "x = 2;",
            "x = 2 = 3",
            r"x = \pm 2 \div",
            "x = 2x3",
            r"x^2 = 4 \Rightarrow x = \pm 2",
            r"x = \frac{1}{0}",
            r"x = \infty",
        ],
    )
    def test_malformed_solutions_are_unparseable(self, step):
        assert verdict_of(SO, "x^2 = 4", step) is UNPARSEABLE

    def test_problem_must_contain_the_variable(self):
        for expression in ["x = x", "5 = 5"]:
            with pytest.raises(InvalidProblemError):
                check_steps(Problem(SO, expression), ["x = 1"])


def test_constants_compare_exactly_even_when_astronomically_large():
    assert verdict_of(S, "10^{400}", "10^{401}") is INCORRECT
    assert verdict_of(S, "10^{400}", "10^{400}") is CORRECT
    assert verdict_of(S, "10^{400}", "10^{400}+1") is INCORRECT  # exact, not tolerance-based
    assert verdict_of(S, "10^{400}x", "10^{400}x+1") is INCORRECT
    assert verdict_of(S, "x", r"x + \frac{1}{10^{12}}") is INCORRECT
    assert verdict_of(S, "10^{400}x", "10^{401}x") is INCORRECT
    assert verdict_of(D, "10^{400}x^2", r"2\cdot 10^{400}x") is CORRECT
    assert verdict_of(D, "10^{400}x^2", "10^{401}x") is INCORRECT


def test_numbers_too_large_to_hold_are_refused_instantly():
    for step in ["9^{9^{9^9}}", "10^{10^{10}}", "x^{10^{400}}"]:
        assert verdict_of(S, "x", step) is UNPARSEABLE


def test_deep_nesting_is_unparseable_not_a_crash():
    assert verdict_of(S, "x", "(" * 250 + "x" + ")" * 250) is UNPARSEABLE
    assert verdict_of(S, "x", r"\frac{" * 80 + "x" + "}{1}" * 80) is UNPARSEABLE


def test_problem_statements_may_not_contain_derivatives_or_unknown_notation():
    for expression in [r"\int 2x\,dx", r"\frac{d}{dx}(x^2)", "(x^2)'", r"\lim_{h\to 0} h", "x^2 3"]:
        with pytest.raises(InvalidProblemError):
            check_steps(Problem(D, expression), ["2x"])


def test_problem_must_contain_the_variable_for_calculus_kinds():
    with pytest.raises(InvalidProblemError):
        check_steps(Problem(D, "t^2"), ["2t"])
    with pytest.raises(InvalidProblemError):
        check_steps(Problem(INT, "5"), ["5x"])
    assert verdict_of(S, "5", "5") is CORRECT  # simplify/equivalent do not need it


def test_all_correct_is_false_while_any_step_is_pending():
    result = check_steps(Problem(D, "x^2"), [r"\frac{d}{dx}(x^2)", "2x"])
    assert [s.verdict for s in result.steps] == [CORRECT, CORRECT]
    assert result.steps[0].pending_derivative and not result.steps[1].pending_derivative
    assert result.all_correct is False
    assert check_steps(Problem(D, "x^2"), ["2x", "x \\cdot 2"]).all_correct is True


def test_square_root_product_shrinks_the_domain_so_it_is_not_plain_correct():
    assert verdict_of(S, "x", "√x√x") is INCONCLUSIVE  # defined only for x >= 0
