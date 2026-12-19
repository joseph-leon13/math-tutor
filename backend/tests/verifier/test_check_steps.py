"""Verifier behavior: the acceptance checks of ADR 0003 and the edge cases around them."""

import pytest

from notebook_tutor.verifier import (
    InvalidProblemError,
    Problem,
    ProblemKind,
    Verdict,
    check_steps,
    verify_answer_key,
)
from notebook_tutor.verifier.latex import MAX_LATEX_LENGTH, Reason

CORRECT, INCORRECT = Verdict.CORRECT, Verdict.INCORRECT
UNPARSEABLE, INCONCLUSIVE = Verdict.UNPARSEABLE, Verdict.INCONCLUSIVE
CHAIN_RULE = r"x^2 e^{3x}"


def verdict_of(kind: str, expression: str, step: str) -> Verdict:
    problem = Problem(ProblemKind(kind), expression)
    return check_steps(problem, [step]).steps[0].verdict


@pytest.mark.parametrize(
    ("step", "expected"),
    [
        (r"2x e^{3x} + x^2 e^{3x}", INCORRECT),  # forgot the inner derivative 3
        (r"2xe^{3x}+3x^2e^{3x}", CORRECT),
        (r"xe^{3x}(2+3x)", CORRECT),
        (r"x e^{3x} (2 + 3x)", CORRECT),
        (r"2x \cdot e^{3x} + 3 x^2 \cdot e^{3x}", CORRECT),
        (r"2x e^{3x} - 3x^2 e^{3x}", INCORRECT),  # sign error
        ("2x e^{3x} − 3x^2 e^{3x}", INCORRECT),  # unicode minus is read as a minus
        (r"2x e^{3x} + 3x^2", INCORRECT),
        (r"3x^2 e^{3x}", INCORRECT),  # lost the product-rule term
        (r"\left(2x + 3x^2\right)e^{3x}", CORRECT),
    ],
)
def test_chain_rule_steps(step, expected):
    assert verdict_of("differentiate", CHAIN_RULE, step) is expected


def test_counterexample_carries_point_both_values_and_finite_difference():
    result = check_steps(
        Problem(ProblemKind.DIFFERENTIATE, CHAIN_RULE), [r"2x e^{3x} + x^2 e^{3x}"]
    ).steps[0]
    found = result.counterexample
    assert found is not None
    assert set(found.point) == {"x"}
    assert found.expected != pytest.approx(found.got)
    # The reference derivative agrees with the numeric derivative of f at that point.
    assert found.finite_difference == pytest.approx(found.expected, rel=1e-6)


@pytest.mark.parametrize(
    "step",
    [
        r"f'(x) = 2x \cdot e^{3x} + 3x^2 \cdot e^{3x}",
        r"= x e^{3x}(2 + 3x)",
        r"\frac{d}{dx}\left(x^2 e^{3x}\right) = 2xe^{3x} + 3x^2 e^{3x}",
        r"y' = 2xe^{3x}+3x^2e^{3x}",
        r"\frac{dy}{dx} = 2xe^{3x}+3x^2e^{3x}",
        r"2xe^{3x}+3x^2e^{3x}.",
    ],
)
def test_labels_leading_equals_and_arrows_are_stripped(step):
    assert verdict_of("differentiate", CHAIN_RULE, step) is CORRECT


def test_unevaluated_prime_is_evaluated_and_flagged_pending():
    """Design-screen step: `f'(x) = 2x e^{3x} + x^2 (e^{3x})'` is a valid product-rule step."""
    step = check_steps(
        Problem(ProblemKind.DIFFERENTIATE, CHAIN_RULE),
        [r"f'(x) = 2x \cdot e^{3x} + x^2 \cdot (e^{3x})'"],
    ).steps[0]
    assert step.verdict is CORRECT
    assert step.pending_derivative is True


def test_wrong_product_rule_with_prime_is_still_incorrect():
    step = check_steps(
        Problem(ProblemKind.DIFFERENTIATE, CHAIN_RULE), [r"2x \cdot (e^{3x})' + x^2"]
    ).steps[0]
    assert step.verdict is INCORRECT


def test_frac_d_dx_form_is_evaluated():
    step = check_steps(
        Problem(ProblemKind.DIFFERENTIATE, CHAIN_RULE),
        [r"2x e^{3x} + x^2 \frac{d}{dx}\left(e^{3x}\right)"],
    ).steps[0]
    assert step.verdict is CORRECT and step.pending_derivative


@pytest.mark.parametrize(
    ("expression", "step", "expected"),
    [
        (r"\sin^2 x + \cos^2 x", "1", CORRECT),
        (r"\sin^2 x + \cos^2 x", "2", INCORRECT),
        (r"1", r"\sin^2 x + \cos^2 x", CORRECT),
        (r"(x+1)^2", "x^2 + 2x + 1", CORRECT),
        (r"(x+1)^2", "x^2 + 1", INCORRECT),
        (r"\frac{x^2-1}{x-1}", "x+1", CORRECT),
        (r"\sqrt{x^2}", r"\left|x\right|", CORRECT),
        (r"\sqrt{x^2}", "x", INCORRECT),
        (r"\tan x", r"\frac{\sin x}{\cos x}", CORRECT),
        (r"\cos(2x)", r"1 - 2\sin^2 x", CORRECT),
        (r"x", "x + 0.5 - 0.5", CORRECT),
    ],
)
def test_simplify_and_trig_identities(expression, step, expected):
    assert verdict_of("simplify", expression, step) is expected


def test_equivalent_kind_behaves_like_simplify():
    assert verdict_of("equivalent", r"(x+1)^2", "x^2+2x+1") is CORRECT


class TestLogDomain:
    """ln(x^2) vs 2 ln x differ for x < 0: skipped points must not cause a false verdict."""

    def test_two_ln_x_is_inconclusive_not_incorrect_and_not_a_crash(self):
        step = check_steps(Problem(ProblemKind.SIMPLIFY, r"\ln(x^2)"), [r"2\ln x"]).steps[0]
        assert step.verdict is INCONCLUSIVE
        assert step.reason is Reason.DOMAIN_DIFFERS and "domain" in step.detail

    def test_ln_abs_form_is_not_incorrect(self):
        assert verdict_of("simplify", r"\ln(x^2)", r"2\ln|x|") in {CORRECT, INCONCLUSIVE}

    def test_wrong_log_identity_is_incorrect(self):
        assert verdict_of("simplify", r"\ln(x^2)", r"2\ln x + 1") is INCORRECT

    def test_derivative_of_ln_x(self):
        assert verdict_of("differentiate", r"\ln x", r"\frac{1}{x}") is CORRECT
        assert verdict_of("differentiate", r"\ln x", r"\frac{1}{x} + 1") is INCORRECT

    def test_log_without_base_is_base_ten(self):
        assert verdict_of("differentiate", r"\log x", r"\frac{1}{x \ln 10}") is CORRECT
        assert verdict_of("differentiate", r"\log x", r"\frac{1}{x}") is INCORRECT


@pytest.mark.parametrize(
    ("step", "expected"),
    [
        ("x^2 + C", CORRECT),
        ("x^2", CORRECT),  # +C is allowed, not required
        ("x^2 + 7", CORRECT),
        (r"\frac{x^2}{1} + C", CORRECT),
        ("x^3 + C", INCORRECT),
        ("2x + C", INCORRECT),  # the integrand itself, not an antiderivative
    ],
)
def test_integrate_checks_by_differentiating_the_answer(step, expected):
    assert verdict_of("integrate", "2x", step) is expected


def test_integrate_by_parts_antiderivative():
    assert verdict_of("integrate", r"x e^x", r"(x - 1)e^x + C") is CORRECT
    assert verdict_of("integrate", r"x e^x", r"x e^x + C") is INCORRECT


class TestSolve:
    QUADRATIC = r"x^2 - 3x + 2 = 0"

    @pytest.mark.parametrize(
        "step",
        [
            "x = 1, x = 2",
            r"x = 1 \text{ or } x = 2",
            "(x-1)(x-2) = 0",
            "x^2 = 3x - 2",
            "x^2 - 3x + 2 = 0",
        ],
    )
    def test_equivalent_forms_of_both_roots_are_correct(self, step):
        assert verdict_of("solve", self.QUADRATIC, step) is CORRECT

    def test_extra_root_is_incorrect_with_counterexample(self):
        result = check_steps(
            Problem(ProblemKind.SOLVE, self.QUADRATIC), ["x = 1, x = 2, x = 3"]
        ).steps[0]
        assert result.verdict is INCORRECT
        assert result.counterexample.point == {"x": 3.0}
        assert result.counterexample.expected == pytest.approx(2.0)

    def test_single_root_of_two_is_partial_inconclusive(self):
        step = check_steps(Problem(ProblemKind.SOLVE, self.QUADRATIC), ["x = 1"]).steps[0]
        assert step.verdict is INCONCLUSIVE and "not stated yet" in step.detail

    def test_equation_that_lost_a_root_is_incorrect(self):
        # dividing x^2 = 3x by x loses x = 0
        problem = Problem(ProblemKind.SOLVE, "x^2 = 3x")
        assert check_steps(problem, ["x - 3 = 0"]).steps[0].verdict is INCORRECT

    def test_plus_minus_roots(self):
        assert verdict_of("solve", "x^2 = 4", r"x = \pm 2") is CORRECT

    def test_problem_without_equals_means_equal_zero(self):
        assert verdict_of("solve", "x^2 - 4", "x = 2, x = -2") is CORRECT

    def test_malformed_equation_is_unparseable(self):
        assert verdict_of("solve", self.QUADRATIC, "x = = 2") is UNPARSEABLE


def test_unparseable_garbage_is_a_verdict_not_an_exception():
    for garbage in ["((", r"\frac{", "&&&", r"\foo", "x = = 2", "2x +"]:
        step = check_steps(Problem(ProblemKind.DIFFERENTIATE, "x^2"), [garbage]).steps[0]
        assert step.verdict is UNPARSEABLE, garbage


@pytest.mark.parametrize("empty", ["", "   ", "=", "f'(x) ="])
def test_empty_step_is_unparseable(empty):
    assert verdict_of("differentiate", "x^2", empty) is UNPARSEABLE


def test_oversized_step_is_unparseable_without_parsing_it():
    huge = "x+" * MAX_LATEX_LENGTH + "x"
    step = check_steps(Problem(ProblemKind.SIMPLIFY, "x"), [huge]).steps[0]
    assert step.verdict is UNPARSEABLE and "characters" in step.detail


def test_step_results_keep_input_order_and_indices():
    result = check_steps(Problem(ProblemKind.DIFFERENTIATE, "x^2"), ["2x", "x", "2x"])
    assert [s.index for s in result.steps] == [0, 1, 2]
    assert [s.verdict for s in result.steps] == [CORRECT, INCORRECT, CORRECT]
    assert result.all_correct is False


def test_unreadable_problem_raises_invalid_problem():
    with pytest.raises(InvalidProblemError):
        check_steps(Problem(ProblemKind.DIFFERENTIATE, "(("), ["x"])
    with pytest.raises(InvalidProblemError):
        check_steps(Problem(ProblemKind.SOLVE, r"\sin x = 0"), ["x = 0"])  # infinitely many roots


def test_verification_is_deterministic():
    problem = Problem(ProblemKind.DIFFERENTIATE, CHAIN_RULE)
    first = check_steps(problem, [r"2x e^{3x} + x^2 e^{3x}"]).steps[0].counterexample
    second = check_steps(problem, [r"2x e^{3x} + x^2 e^{3x}"]).steps[0].counterexample
    assert first == second


def test_verify_answer_key_uses_the_same_machinery():
    problem = Problem(ProblemKind.DIFFERENTIATE, CHAIN_RULE)
    assert verify_answer_key(problem, r"xe^{3x}(2+3x)").verdict is CORRECT
    assert verify_answer_key(problem, r"2xe^{3x}").verdict is INCORRECT
    assert verify_answer_key(Problem(ProblemKind.SOLVE, "x^2=4"), "x = 2").verdict is INCONCLUSIVE


JUNK_SUFFIXES = [
    r"\div",
    ", 3x",
    "; 3x",
    ") + 7",
    r"\quad 9",
    r"\qquad 9",
    "}",
    "(",
    "{",
    "<",
    r"\le",
    r"\ge",
    "<= 3x",
    ">= 3x",
    r"\pm 3x",
    r"\pm",
    "+",
]


@pytest.mark.parametrize("suffix", JUNK_SUFFIXES)
def test_junk_after_a_complete_expression_is_unparseable(suffix):
    """F2: the parser must consume every token; leftover input never gets silently dropped."""
    for kind, expression, base in [
        ("differentiate", "x^2", "2x"),
        ("simplify", "2x", "2x"),
        ("integrate", "2x", "x^2"),
    ]:
        assert verdict_of(kind, expression, f"{base} {suffix}") is UNPARSEABLE, (kind, suffix)


@pytest.mark.parametrize("junk", ["x = 1 \\pm 2 \\pm 3", "x = 3 \\quad x = 4"])
def test_junk_in_solve_steps_is_unparseable(junk):
    assert verdict_of("solve", "x - 3 = 0", junk) is UNPARSEABLE


@pytest.mark.parametrize("step", ["x >= 3", r"x \le 3", "x < 3"])
def test_inequality_steps_are_unparseable(step):
    assert verdict_of("solve", "x - 3 = 0", step) is UNPARSEABLE


def test_bare_value_after_a_comma_is_a_root_claim_and_judged():
    """`x = 3, 7` claims the roots {3, 7}; 7 is not a root of x - 3 = 0, so it is incorrect."""
    problem = Problem(ProblemKind.SOLVE, "x - 3 = 0")
    result = check_steps(problem, ["x = 3, 7", "x = 3, 3"]).steps
    assert result[0].verdict is INCORRECT
    assert result[0].counterexample.point == {"x": 7.0}
    assert result[1].verdict is CORRECT
    assert verdict_of("solve", "x^2 = 4", "x = 2, -2") is CORRECT
    assert verdict_of("solve", "x^2 = 4", "x = 2, x = -2") is CORRECT


def test_every_comma_piece_must_parse_fully():
    assert verdict_of("solve", "x^2 = 4", "x = 2, x = ") is UNPARSEABLE
    assert verdict_of("solve", "x^2 = 4", "x = 2, 3x}") is UNPARSEABLE


@pytest.mark.parametrize("problem_expression", [r"\int 2x\,dx", r"\int 2x dx"])
def test_integral_in_the_problem_is_rejected_not_evaluated(problem_expression):
    with pytest.raises(InvalidProblemError):
        check_steps(Problem(ProblemKind.INTEGRATE, problem_expression), ["x^2 + C"])


@pytest.mark.parametrize("problem_expression", [r"\frac{d}{dx}(x^2)", "(x^2)'", r"\sin(x)'"])
def test_derivative_in_the_problem_is_rejected_not_evaluated(problem_expression):
    for kind in (ProblemKind.DIFFERENTIATE, ProblemKind.SIMPLIFY, ProblemKind.SOLVE):
        with pytest.raises(InvalidProblemError):
            check_steps(Problem(kind, problem_expression), ["2x"])


def test_pending_derivatives_in_student_steps_are_still_evaluated():
    assert verdict_of("differentiate", "x^2", r"\frac{d}{dx}(x^2)") is CORRECT


@pytest.mark.parametrize("step", [r"\sin(x)'", r"(\sin x)'"])
def test_prime_after_a_function_application_wraps_the_whole_application(step):
    # d/dx sin x = cos x. The old rewrite produced \sin \frac{d}{dx}((x)) -> false incorrect.
    assert verdict_of("differentiate", r"\sin x", step) is CORRECT


def test_prime_on_a_bare_letter_is_unparseable():
    assert verdict_of("differentiate", r"\sin x", r"\sin x'") is UNPARSEABLE


def test_prime_wrapping_matches_the_derivative():
    problem = Problem(ProblemKind.SIMPLIFY, r"\cos x")
    assert check_steps(problem, [r"\sin(x)'", r"(\sin x)'"]).steps[0].verdict is CORRECT
    assert check_steps(problem, [r"\sin(x)'", r"(\sin x)'"]).steps[1].verdict is CORRECT
    assert verdict_of("simplify", "2x", "(x^2)'") is CORRECT
    assert verdict_of("simplify", r"\cos(2x)\cdot 2", r"(\sin(2x))'") is CORRECT


BANNED_NAMES = {"sympify", "parse_expr", "parse_latex", "__import__", "importlib", "exec", "eval"}


def tripwire_hits(source: str) -> list[str]:
    """What the source-level gate flags. A TRIPWIRE, not a proof: SymPy can still be reached by
    dynamic means (getattr with a built string, sys.modules lookups) that no static scan sees.
    The real guarantee is that the verifier only ever calls the strict reader in `latex/`."""
    import ast

    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found += [a.name for a in node.names if a.name.startswith("sympy.parsing")]
            found += [a.name for a in node.names if a.name.split(".")[0] in BANNED_NAMES]
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if module.startswith("sympy.parsing") or module.split(".")[0] in BANNED_NAMES:
                found.append(module)
            if module == "sympy" and any(a.name in {"parsing"} | BANNED_NAMES for a in node.names):
                found.append("from sympy import <banned>")
        elif isinstance(node, ast.Attribute) and (
            node.attr == "parsing" or node.attr in BANNED_NAMES
        ):
            found.append(f"attribute .{node.attr}")
        elif isinstance(node, ast.Name) and node.id in BANNED_NAMES:
            found.append(f"name {node.id}")
        elif isinstance(node, ast.Call) and getattr(node.func, "id", "") == "S":
            if node.args and isinstance(node.args[0], ast.Constant | ast.JoinedStr):
                found.append("S(<string>)")
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if "sympy.parsing" in node.value or "parse_latex" in node.value:
                found.append(f"string {node.value[:40]!r}")
    return found


def test_sympy_parsing_and_string_evaluation_are_never_used_in_any_form():
    """Chokepoint gate: sympy's LaTeX parsers and string evaluators (sympify, parse_expr, S('..'),
    eval, exec, importlib) silently reinterpret input. Nothing under src/ may use them."""
    from pathlib import Path

    import notebook_tutor

    for path in Path(notebook_tutor.__file__).parent.rglob("*.py"):
        assert tripwire_hits(path.read_text()) == [], path
    for sneaky in [
        "import sympy.parsing.latex as L",
        "from sympy.parsing.latex import parse_latex as pl",
        "from sympy import parsing",
        "import sympy\nsympy.parsing.latex",
        "import importlib\nimportlib.import_module('sympy.parsing.latex')",
        "import sympy\nsympy.sympify('2x')",
        "from sympy import sympify",
        "from sympy import S\nS('x^2')",
        "import sympy\nsympy.parse_expr('x')",
        "m = __import__('sympy')",
        "exec('x = 1')",
        "eval('1+1')",
    ]:
        assert tripwire_hits(sneaky), sneaky
