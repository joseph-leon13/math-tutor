"""POST /check: deterministic step verdicts (ADR 0003). No model is involved."""

from fastapi import APIRouter

from notebook_tutor.api.deps import CheckRunnerDep
from notebook_tutor.core.exceptions import InvalidProblemRequestError
from notebook_tutor.schemas.check import CheckRequest, CheckResponse
from notebook_tutor.verifier import InvalidProblemError, Problem

router = APIRouter(tags=["check"])


@router.post("/check")
async def check(request: CheckRequest, runner: CheckRunnerDep) -> CheckResponse:
    """One verdict per step. A bad step is a verdict; a bad *problem* is 422 INVALID_PROBLEM."""
    problem = Problem(request.problem.kind, request.problem.expression, request.problem.variable)
    try:
        result = await runner.run(problem, request.steps_latex)
    except InvalidProblemError as error:
        raise InvalidProblemRequestError(str(error)) from error
    return CheckResponse.from_domain(result)
