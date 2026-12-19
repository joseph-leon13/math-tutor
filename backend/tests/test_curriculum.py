from datetime import UTC, datetime
from graphlib import TopologicalSorter

import numpy as np
import pytest

from notebook_tutor.curriculum.catalog import CATALOG, SKILLS, make_session, variant
from notebook_tutor.curriculum.progress import final_answer
from notebook_tutor.schemas.check import StepOut
from notebook_tutor.schemas.study import StartSession
from notebook_tutor.verifier import Problem, check_steps


def test_curriculum_is_a_closed_dag():
    assert len(SKILLS) == len(CATALOG)
    graph = TopologicalSorter({skill.id: skill.needs for skill in SKILLS})
    assert set(graph.static_order()) == set(CATALOG)


@pytest.mark.parametrize("skill", SKILLS, ids=lambda s: s.id)
@pytest.mark.parametrize("n", range(2, 11))
def test_all_worked_answers_are_verified(skill, n):
    problem, key = variant(skill, n)
    checked = check_steps(Problem(**problem.model_dump()), [key])
    assert checked.all_correct, checked.steps
    attempt = make_session(
        StartSession(skill_id=skill.id, difficulty=1 + (n - 2) // 3),
        number=(n - 2) % 3,
        now=datetime(2026, 1, 1, tzinfo=UTC),
    )
    assert attempt.problem == problem
    assert len(attempt.hints) == 3 and attempt.hints[-1] == key
    assert key not in attempt.hints[0] and key not in attempt.hints[1]
    assert final_answer(attempt, StepOut.from_domain(checked.steps[0]))


@pytest.mark.parametrize(
    ("latex", "complete"),
    [
        (r"f^{\prime}(x)=2x+1", True),
        ("f'(x)=2x+1", True),
        (r"\frac{dy}{dx}=2x+1", True),
        ("f(x)=x^2+x", False),
        ("f''(x)=2", False),
        ("(x^2+x)'", False),
    ],
)
def test_only_first_derivatives_finish_the_problem(latex, complete):
    s = make_session(
        StartSession(skill_id="calc1.derivative_rules"), 0, datetime(2026, 1, 1, tzinfo=UTC)
    )
    checked = check_steps(Problem(**s.problem.model_dump()), [latex])
    assert checked.steps[0].verdict == "correct"
    assert final_answer(s, StepOut.from_domain(checked.steps[0])) == complete


@pytest.mark.parametrize("skill", SKILLS, ids=lambda s: s.id)
def test_every_difficulty_changes_the_problem_and_answer(skill):
    pairs = [variant(skill, n) for n in range(2, 11)]
    assert len({problem.expression for problem, key in pairs}) == len(pairs)
    assert len({key for problem, key in pairs}) == len(pairs)


@pytest.mark.parametrize("skill", SKILLS, ids=lambda s: s.id)
def test_stretch_changes_scaffolding_and_experiments_have_finite_outputs(skill):
    def assign(difficulty, mode="practice"):
        return make_session(
            StartSession(skill_id=skill.id, difficulty=difficulty, mode=mode),
            0,
            datetime(2026, 1, 1, tzinfo=UTC),
        )

    warmup, stretch = assign(1), assign(3)
    assert warmup.hints[0] != stretch.hints[0]
    assert warmup.hints[1] != stretch.hints[1]
    assert assign(3, "exam").hints == []
    assert assign(1, "placement").hints == []
    assert all(
        point.strip() for question in [warmup.claim, *warmup.defense] for point in question.points
    )
    samples = np.array([-3.0, -2.0, -1.0, 0.0, 0.25, 1.0, 1.5, 2.0])
    expected = skill.predict(samples)
    assert expected.shape == samples.shape
    assert np.isfinite(expected).all()
    assert np.any(expected != 0), "The starter should fail without an implementation."


def test_catalog_courses_are_reachable_and_have_specific_questions():
    assert [skill.id for skill in SKILLS if not skill.needs] == [
        "algebra.linear",
        "stats.mean",
        "ml.dataset",
        "nn.pixels",
    ]
    assert len({skill.challenge for skill in SKILLS}) == len(SKILLS)
    for skill in SKILLS:
        assert all(CATALOG[dependency].tier <= skill.tier for dependency in skill.needs)
    # New branches build on the previous subjects without changing the diagnostic order.
    assert [skill.id for skill in SKILLS[:3]] == [
        "algebra.linear",
        "algebra.fractions",
        "algebra.function_composition",
    ]
