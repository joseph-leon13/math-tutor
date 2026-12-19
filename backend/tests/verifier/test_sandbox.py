"""Hostile-input guard: a runaway expression is killed, reported, and the next step still works."""

import os
import signal
import threading

import pytest

from notebook_tutor.verifier import (
    InvalidProblemError,
    Problem,
    ProblemKind,
    Verdict,
)
from notebook_tutor.verifier.latex import Reason
from notebook_tutor.verifier.sandbox import VerifierSandbox


@pytest.fixture(scope="module")
def sandbox():
    box = VerifierSandbox(step_timeout_seconds=3, total_budget_seconds=30)
    yield box
    box.close()


def test_runaway_expression_times_out_and_worker_recovers(sandbox):
    result = sandbox.check(HEAVY, ["(x+1)^{900}", HEAVY_STEP, "(x+1)^{900}"])
    assert [s.verdict for s in result.steps] == [
        Verdict.CORRECT,
        Verdict.INCONCLUSIVE,
        Verdict.CORRECT,
    ]
    assert "exceeded" in result.steps[1].detail


def test_invalid_problem_propagates(sandbox):
    with pytest.raises(InvalidProblemError):
        sandbox.check(Problem(ProblemKind.DIFFERENTIATE, "(("), ["x"])


GOOD = Problem(ProblemKind.DIFFERENTIATE, "x^2")
# Within the accepted notation but genuinely slow (~15 s in sympy's expand): the case the sandbox
# exists for now that the reader itself refuses astronomically large numbers.
HEAVY = Problem(ProblemKind.SIMPLIFY, "(x+1)^{900}")
HEAVY_STEP = "(x^2+2x+1)^{450}"


def verdicts(result):
    return [(s.latex, s.verdict) for s in result.steps]


def test_invalid_problem_does_not_desync_later_requests():
    """F1: each request must get its own steps, never a previous request's leftovers."""
    box = VerifierSandbox(step_timeout_seconds=5)
    try:
        with pytest.raises(InvalidProblemError):
            box.check(Problem(ProblemKind.DIFFERENTIATE, r"\foo{"), ["x"])
        first = box.check(GOOD, ["2x", "x"])
        second = box.check(GOOD, ["3x"])
        third = box.check(GOOD, ["2x"])
    finally:
        box.close()
    assert verdicts(first) == [("2x", Verdict.CORRECT), ("x", Verdict.INCORRECT)]
    assert verdicts(second) == [("3x", Verdict.INCORRECT)]
    assert verdicts(third) == [("2x", Verdict.CORRECT)]


def test_requests_after_a_timeout_return_their_own_steps():
    box = VerifierSandbox(step_timeout_seconds=2)
    try:
        timed_out = box.check(HEAVY, [HEAVY_STEP])
        after = box.check(GOOD, ["2x"])
        again = box.check(GOOD, ["x", "2x"])
    finally:
        box.close()
    assert timed_out.steps[0].verdict is Verdict.INCONCLUSIVE
    assert verdicts(after) == [("2x", Verdict.CORRECT)]
    assert verdicts(again) == [("x", Verdict.INCORRECT), ("2x", Verdict.CORRECT)]


def test_requests_after_a_worker_crash_return_their_own_steps():
    box = VerifierSandbox(step_timeout_seconds=20)
    try:
        box.check(GOOD, ["2x"])  # warm worker
        killer = threading.Timer(1.0, lambda: box._process.kill())
        killer.start()
        crashed = box.check(HEAVY, [HEAVY_STEP])  # worker is killed while computing
        killer.join()
        after = box.check(GOOD, ["2x", "3x"])
    finally:
        box.close()
    assert "crashed" in crashed.steps[0].detail
    assert verdicts(after) == [("2x", Verdict.CORRECT), ("3x", Verdict.INCORRECT)]


def test_stale_messages_from_an_earlier_request_are_discarded():
    box = VerifierSandbox(step_timeout_seconds=5)
    try:
        box.check(GOOD, ["2x"])
        # Ask the worker something the parent never waits for: its answers (step + done, id 999)
        # are now stray messages queued on the pipe ahead of the next real request's answers.
        box._connection.send(("check", 999, GOOD, ["x", "x", "x"], 0))
        result = box.check(GOOD, ["2x"])
    finally:
        box.close()
    assert verdicts(result) == [("2x", Verdict.CORRECT)]


def test_worker_killed_between_requests_is_replaced_without_a_false_crash_report():
    """A worker that died BEFORE the request must not turn the first step into 'crashed'."""
    box = VerifierSandbox(step_timeout_seconds=10)
    try:
        box.check(GOOD, ["2x"])
        for _ in range(3):  # immediately after the kill is_alive() may still say True
            os.kill(box._process.pid, signal.SIGKILL)
            result = box.check(GOOD, ["2x", "3x"])
            assert verdicts(result) == [("2x", Verdict.CORRECT), ("3x", Verdict.INCORRECT)]
            assert all("crash" not in step.detail for step in result.steps)
    finally:
        box.close()


def test_timeouts_carry_the_timeout_reason():
    box = VerifierSandbox(step_timeout_seconds=2)
    try:
        result = box.check(HEAVY, [HEAVY_STEP])
    finally:
        box.close()
    assert result.steps[0].reason is Reason.TIMEOUT
