"""Exercise the same chains and labels through verification and study completion."""

from datetime import UTC, datetime

import pytest

from notebook_tutor.curriculum.catalog import make_session
from notebook_tutor.curriculum.progress import final_answer
from notebook_tutor.schemas.check import StepOut
from notebook_tutor.schemas.study import StartSession
from notebook_tutor.verifier import Problem, check_steps


@pytest.mark.parametrize(
    "skill,latex,done",
    [
        ("calc1.derivative_rules", "2x+1=1+2x", True),
        ("calc1.derivative_rules", "f^{(1)}(x)=2x+1", True),
        ("calc1.derivative_rules", "f^{(2)}(x)=2", False),
        ("calc1.derivative_rules", "f(x)=x^2+x", False),
        ("calc2.antiderivative", "x^2+C=C+x^2", True),
        ("calc2.antiderivative", "f(x)=2x", False),
        ("calc2.antiderivative", "F(x)=x^2+C", True),
    ],
)
def test_completion(skill, latex, done):
    session = make_session(StartSession(skill_id=skill), 0, datetime.now(UTC))
    step = check_steps(Problem(**session.problem.model_dump()), [latex]).steps[0]
    assert step.verdict == "correct"
    assert final_answer(session, StepOut.from_domain(step)) is done
