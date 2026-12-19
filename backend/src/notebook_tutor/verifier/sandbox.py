"""Run the verifier in a killable worker process so hostile input cannot hang or OOM the server.

One spawned worker is reused between requests. If a step exceeds `step_timeout_seconds` (or the
worker dies) it is killed, that step is reported `inconclusive`, and a fresh worker continues
with the remaining steps. `total_budget_seconds` bounds a whole request.
"""

import itertools
import multiprocessing
import threading
import time
from multiprocessing.connection import Connection
from typing import NamedTuple

from notebook_tutor.verifier.latex import Reason
from notebook_tutor.verifier.models import (
    CheckResult,
    InvalidProblemError,
    Problem,
    StepResult,
    Verdict,
)
from notebook_tutor.verifier.worker import serve

STARTUP_TIMEOUT_SECONDS = 60.0
PING_TIMEOUT_SECONDS = 2.0
_spawn = multiprocessing.get_context("spawn")


class Failure(NamedTuple):
    """Why a request (or the rest of it) could not be verified."""

    reason: Reason
    detail: str


class VerifierSandbox:
    """Thread-safe, blocking `check`; call it from `asyncio.to_thread` in async code."""

    def __init__(
        self,
        step_timeout_seconds: float = 8.0,
        total_budget_seconds: float = 30.0,
        memory_limit_bytes: int = 2 * 1024**3,
    ) -> None:
        self._step_timeout = step_timeout_seconds
        self._total_budget = total_budget_seconds
        self._memory_limit = memory_limit_bytes
        self._lock = threading.Lock()
        self._request_ids = itertools.count(1)
        self._process: multiprocessing.process.BaseProcess | None = None
        self._connection: Connection | None = None

    def check(self, problem: Problem, steps_latex: list[str]) -> CheckResult:
        """All step verdicts; raises InvalidProblemError when the problem itself is unusable."""
        with self._lock:
            deadline = time.monotonic() + self._total_budget
            results: list[StepResult] = []
            while len(results) < len(steps_latex):
                failure = self._run(problem, steps_latex, results, deadline)
                if failure is None:
                    break
                self._kill()  # any failure leaves the worker in an unknown state
                index = len(results)
                if index < len(steps_latex):
                    results.append(
                        StepResult(
                            index,
                            steps_latex[index],
                            Verdict.INCONCLUSIVE,
                            detail=failure.detail,
                            reason=failure.reason,
                        )
                    )
            return CheckResult(problem, tuple(results))

    def close(self) -> None:
        """Stop the worker (idempotent)."""
        with self._lock:
            self._kill()

    def _run(
        self, problem: Problem, steps: list[str], results: list[StepResult], deadline: float
    ) -> Failure | None:
        """Send one request and collect its results into `results`.

        Returns None when the request finished cleanly, else a failure note (the caller kills the
        worker). Messages carry the request id; ones from another request are discarded, and any
        malformed or out-of-order message is a protocol anomaly (failure)."""
        if time.monotonic() >= deadline:
            return Failure(Reason.TIMEOUT, "verification time budget for this request was used up")
        connection = self._ensure_worker()
        if connection is None:
            return Failure(Reason.WORKER_FAILURE, "verifier worker failed to start")
        request_id = next(self._request_ids)
        try:
            connection.send(("check", request_id, problem, steps, len(results)))
        except (OSError, ValueError):
            return Failure(Reason.WORKER_FAILURE, "verifier worker is not accepting requests")
        while True:
            remaining = deadline - time.monotonic()
            if not connection.poll(max(0.0, min(self._step_timeout, remaining))):
                return Failure(
                    Reason.TIMEOUT,
                    f"verification exceeded {self._step_timeout:g} s (expression too hard)",
                )
            try:
                message = connection.recv()
            except (EOFError, OSError):
                return Failure(
                    Reason.WORKER_FAILURE, "verifier worker crashed (expression too large)"
                )
            if not _is_message(message):
                return Failure(Reason.WORKER_FAILURE, "verifier protocol error (malformed message)")
            if message[1] != request_id:
                continue  # a late message of an earlier request: never belongs to this one
            kind = message[0]
            if kind == "step":
                if message[2].index != len(results):
                    return Failure(
                        Reason.WORKER_FAILURE, "verifier protocol error (step out of order)"
                    )
                results.append(message[2])
            elif kind == "done":
                return None
            elif kind == "invalid_problem":
                raise InvalidProblemError(message[2])
            elif kind == "error":
                return Failure(Reason.WORKER_FAILURE, f"verifier worker error ({message[2][:80]})")
            else:
                return Failure(Reason.WORKER_FAILURE, "verifier protocol error (unknown message)")

    def _ensure_worker(self) -> Connection | None:
        """A live worker: the reused one if it answers a ping, else a freshly spawned one.

        The ping is what separates "the worker was already dead before this request" (replace it
        silently) from "this request killed it" (report a crash)."""
        if self._process is not None and self._process.is_alive() and self._connection:
            if self._responds(self._connection):
                return self._connection
        self._kill()
        parent, child = _spawn.Pipe()
        process = _spawn.Process(target=serve, args=(child, self._memory_limit), daemon=True)
        process.start()
        child.close()
        self._process, self._connection = process, parent
        if parent.poll(STARTUP_TIMEOUT_SECONDS):
            try:
                if parent.recv() == ("ready",):
                    return parent
            except (EOFError, OSError):
                pass
        self._kill()
        return None

    def _responds(self, connection: Connection) -> bool:
        ping_id = next(self._request_ids)
        try:
            connection.send(("ping", ping_id))
            while connection.poll(PING_TIMEOUT_SECONDS):
                message = connection.recv()
                if _is_message(message) and message[:2] == ("pong", ping_id):
                    return True  # anything else is a stale message of an old request
        except (EOFError, OSError, ValueError):
            return False
        return False

    def _kill(self) -> None:
        if self._process is not None:
            self._process.kill()
            self._process.join(timeout=5)
        if self._connection is not None:
            self._connection.close()
        self._process = self._connection = None


def _is_message(message: object) -> bool:
    """A worker message is a tuple whose second item is the integer request id."""
    return (
        isinstance(message, tuple)
        and len(message) >= 2
        and isinstance(message[0], str)
        and isinstance(message[1], int)
    )
