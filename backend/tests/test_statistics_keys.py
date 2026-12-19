"""Cross-check numeric targets independently from the verifier's reference equations."""

import re
from fractions import Fraction as F
from math import comb
from statistics import linear_regression

import pytest

from notebook_tutor.curriculum.catalog import CATALOG, STATISTICS, variant
from notebook_tutor.verifier import Problem, check_steps


@pytest.mark.parametrize("skill", STATISTICS, ids=lambda s: s.id)
def test_wrong_numeric_answers_are_rejected(skill):
    for n in range(2, 11):
        problem, key = variant(skill, n)
        wrong = f"x=({key.removeprefix('x=')})+1"
        checked = check_steps(Problem(**problem.model_dump()), [wrong])
        assert checked.steps[0].verdict == "incorrect", (skill.id, n, wrong)


def value(skill, n):
    _, key = CATALOG["stats." + skill].problem(n)
    return F(re.sub(r"\\frac\{(-?\d+)\}\{(\d+)\}", r"\1/\2", key))


@pytest.mark.parametrize("n", range(2, 11))
def test_box_plot_fences(n):
    q1, q3 = (10, 10 + n) if n < 5 else (12, 12 + n) if n < 8 else (4, n + 4)
    fence = (q1 - F(3, 2) * (q3 - q1)) if 5 <= n < 8 else (q3 + F(3, 2) * (q3 - q1))
    assert value("outliers", n) == fence


@pytest.mark.parametrize("n", range(2, 11))
def test_exact_tests_and_prediction(n):
    flips = n if n < 5 else n + 1 if n < 8 else n + 4
    heads = n if n < 5 else 0 if n < 8 else flips - 1
    tail = sum(
        comb(flips, j)
        for j in range(flips + 1)
        if (j >= heads if n < 5 else abs(2 * j - flips) >= abs(2 * heads - flips))
    )
    assert value("pvalue", n) == F(tail, 2**flips)
    assert value("slope", n) == (
        linear_regression([0, 1, 2], [2, n + 3, 2 + 2 * n]).slope if n < 8 else F(n, 1000)
    )
    assert value("validation", n) == (F(sum([1, 2, n]), 3) if n < 8 else F(sum([2, n, n, n]), 4))
    assert value("ridge", n) * (6 if n < 8 else 4 + n) == (n if n < 8 else 20)
    assert value("classification", n) == F(n, n + (3 if n < 8 else 11))
    p = value("logistic", n)
    assert p / (1 - p) == F(n, 1 if n < 8 else 7)
    assert value("prediction", n) == (2 + 3 * n if n < 8 else 45 - F(n, 5) * 5)


@pytest.mark.parametrize("skill", STATISTICS, ids=lambda s: s.id)
def test_numeric_variants_are_distinct_and_self_contained(skill):
    prompts = [skill.problem(n)[0] for n in range(2, 11)]
    assert all(len(text) > 25 and "{" not in text for text in prompts)
    assert len(set(prompts)) == 9
    assert len({value(skill.id.removeprefix("stats."), n) for n in range(2, 11)}) == 9
