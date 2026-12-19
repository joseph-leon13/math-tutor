"""Generated invariants and examples for OCR perception only."""

from itertools import product

import pytest

from notebook_tutor.ink_cleanup import normalize_latex, prime_risk
from notebook_tutor.verifier import ProblemKind


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (r"\[f(x)=2xe^{3x}+3x^{2}e^{3x}\]", "f(x)=2xe^{3x}+3x^{2}e^{3x}"),
        (r"\[ {\frac{d}{dx}}{\sqrt{x^{2}+1}} \]", r"\frac{d}{dx}\sqrt{x^{2}+1}"),
        (r"$ {\sqrt{x}} {\frac{1}{x}} $", r"\sqrt{x} \frac{1}{x}"),
        (r"\({{f'(x)=2x}}\)", "f'(x)=2x"),
        (r"$$ \frac{x}{y} $$", r"\frac{x}{y}"),
    ],
)
def test_wrappers(raw: str, expected: str) -> None:
    assert normalize_latex(raw) == expected


@pytest.mark.parametrize(
    "latex",
    [
        r"{x+1}^2",
        r"x^{2}",
        r"{x}{+1}",
        r"{2}{3}",
        r"{x+y}{z}",
        r"\sin{x}y",
        r"\frac{d}{dx}{x+1}",
        r"\sqrt{{x}}",
        r"\[x\]\[y\]",
        r"$x$+$y$",
        r"{\sqrt{x}}{\sqrt{y}}^2",
        r"\{x\}",
        "{x",
        "x}",
        r"{x}{y}}",
        r"{\unknown{a}}{b}",
    ],
)
def test_uncertain_groups_pass_through(latex: str) -> None:
    assert normalize_latex(latex) == latex


def test_generated_idempotence_even_for_malformed_input() -> None:
    fragments = ["x", "{", "}", " ", "$", r"\[", r"\]", r"\frac{d}{dx}", r"{\sqrt{x}}", "'"]
    for parts in product(fragments, repeat=4):
        cleaned = normalize_latex("".join(parts))
        assert normalize_latex(cleaned) == cleaned


def test_wrapping_never_changes_a_formula_or_its_prime_count() -> None:
    for base, power, primes, rhs in product(
        ["f", "g", "y"], ["", "^{2}"], ["", "'", "′", r"\prime"], ["x", r"\sqrt{x}", r"\frac{1}{x}"]
    ):
        formula = f"{base}{primes}(x)={rhs}{power}"
        assert normalize_latex(r"\[ {{" + formula + r"}} \]") == formula


@pytest.mark.parametrize("label", ["f(x)", "g(t)", "H", "y", r"f\,\left(x\right)", "{f}(x)"])
def test_unprimed_claim_requires_confirmation_only_for_derivatives(label: str) -> None:
    assert prime_risk(f"{label} = 2x", ProblemKind.DIFFERENTIATE)
    assert prime_risk(f"2x = {label}", ProblemKind.DIFFERENTIATE)
    assert not prime_risk(f"{label} = 2x", ProblemKind.SIMPLIFY)


@pytest.mark.parametrize("label", [r"\dot{f}", r"\acute g", r"\dot{{y}}"])
def test_accents_are_flagged_and_preserved(label: str) -> None:
    formula = f"{label}(x)=2x"
    assert normalize_latex(formula) == formula
    assert prime_risk(formula, ProblemKind.SIMPLIFY)


@pytest.mark.parametrize(
    "label", ["f'(x)", "f′(x)", r"f^{\prime}(x)", r"f\prime(x)", r"\dot{x}", "x"]
)
def test_no_suspected_prime_loss(label: str) -> None:
    assert not prime_risk(f"{label}=2x", ProblemKind.DIFFERENTIATE)


@pytest.mark.parametrize(
    "text,flag",
    [
        (r"y=v(x^2+1)", "radical_risk"),
        (r"V\left(x\right)", "radical_risk"),
        (r"\frac{1}{2}", "grouping_risk"),
        ("a/b", "grouping_risk"),
        ("f(x)=2x", "prime_risk"),
    ],
)
def test_suspicious_readings_are_only_flagged(text, flag):
    from notebook_tutor.ink_cleanup import reading_flags

    assert flag in reading_flags(text, ProblemKind.DIFFERENTIATE)
    assert normalize_latex(text) == text
