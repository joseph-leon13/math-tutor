"""Child-process entry for the verifier sandbox: serves check requests over a pipe.

Protocol (every message echoes the request id so the parent can discard strays):
  parent -> worker: ("check", request_id, problem, steps, start) | ("ping", id) | ("stop",)
  worker -> parent: ("ready",) once, then per request any number of
                    ("step", request_id, StepResult) and EXACTLY ONE terminal message:
                    ("done", id) | ("invalid_problem", id, text) | ("error", id, text);
                    a ping is answered by ("pong", id)

Runs with an address-space limit so a hostile `9^{9^{9^9}}` dies here, not in the API server.
"""

import resource
from multiprocessing.connection import Connection

from notebook_tutor.verifier.engine import iter_check_steps
from notebook_tutor.verifier.models import InvalidProblemError, Problem, ProblemKind


def serve(connection: Connection, memory_limit_bytes: int) -> None:
    """Warm up, announce readiness, then answer check requests until told to stop."""
    resource.setrlimit(resource.RLIMIT_AS, (memory_limit_bytes, memory_limit_bytes))
    list(iter_check_steps(Problem(ProblemKind.SIMPLIFY, "x"), ["x"]))  # compile the parser
    connection.send(("ready",))
    while True:
        try:
            message = connection.recv()
        except EOFError:
            return
        if message[0] == "stop":
            return
        if message[0] == "ping":
            connection.send(("pong", message[1]))
            continue
        _, request_id, problem, steps, start = message
        connection.send(_answer(connection, request_id, problem, steps, start))


def _answer(connection: Connection, request_id: int, problem, steps, start: int) -> tuple:
    """Stream the step results; return the single terminal message for this request."""
    try:
        for result in iter_check_steps(problem, steps, start):
            connection.send(("step", request_id, result))
    except InvalidProblemError as error:
        return ("invalid_problem", request_id, str(error))
    except Exception as error:  # incl. MemoryError: report, the parent recycles this worker
        return ("error", request_id, f"{type(error).__name__}: {error}")
    return ("done", request_id)
