"""How /check executes the verifier: sandboxed worker process (default) or inline (tests)."""

import asyncio
from typing import Protocol

from notebook_tutor.verifier import CheckResult, Problem, check_steps
from notebook_tutor.verifier.sandbox import VerifierSandbox


class CheckRunner(Protocol):
    """Async facade over the verifier; raises InvalidProblemError for a bad problem."""

    async def run(self, problem: Problem, steps_latex: list[str]) -> CheckResult: ...

    async def aclose(self) -> None: ...


class SandboxRunner:
    """Production runner: killable subprocess with timeouts and a memory cap."""

    def __init__(self, sandbox: VerifierSandbox) -> None:
        self._sandbox = sandbox

    async def run(self, problem: Problem, steps_latex: list[str]) -> CheckResult:
        return await asyncio.to_thread(self._sandbox.check, problem, steps_latex)

    async def aclose(self) -> None:
        await asyncio.to_thread(self._sandbox.close)


class InlineRunner:
    """In-process runner for fast tests; NOT safe against hostile input."""

    async def run(self, problem: Problem, steps_latex: list[str]) -> CheckResult:
        return await asyncio.to_thread(check_steps, problem, steps_latex)

    async def aclose(self) -> None:
        return None
