"""Failure type of the strict reader and the stable machine-readable reason codes.

`Reason` is part of the API contract: the Phase 4 tutor keys its message templates off these
strings, so values are never renamed or reused; new codes may be added.
"""

from enum import StrEnum


class Reason(StrEnum):
    """Why a step got its verdict (`StepResult.reason`; null when plainly correct).

    unparseable verdicts
      unsupported_notation  a command, character or construct outside the accepted subset
      ambiguous_notation    notation we refuse to guess (`2x3`, `1\\frac12`, `|2|x|+1|` ...)
      unknown_symbol        a letter that is not the variable, a problem letter, or an allowed C
      malformed_expression  unbalanced, truncated or otherwise not an expression
      mixed_list            a solve list mixing solved forms (x = 2) with other equations
      empty_step            nothing (or only a label) was written
      not_an_equation       a solve step with no `=` (write x = 2)
      too_complex           nesting, size or number magnitude beyond what we evaluate
      undefined_value       the step divides by zero / is infinite
    incorrect verdicts
      not_equivalent        sampled values (or a proved nonzero difference) disagree
      extra_root            claims a solution the problem does not have
      lost_root             an equation step lost a solution (or claims no solution wrongly)
      not_real              claims a root, or contains a constant, that is not a real number
      extraneous_root       claims a value outside the problem's own real domain (check it in the
                            original equation)
      empty_domain          an antiderivative that is defined nowhere on the reals (or nowhere the
                            integrand is)
    inconclusive verdicts
      gained_roots          an equation step gained roots (squaring, clearing denominators): a valid
                            move; check the candidates against the original equation
      complex_roots_differ  real solution sets agree, complex ones differ (x-1=0 for x^3-1=0)
      domain_differs        the two sides are defined on different real domains
      unproven              no proof, but every usable sample point agrees
      missing_roots         every stated value is a root, but not all roots are stated yet
      contradiction         a constant false statement (`1 = 0`) says nothing about the variable
      identity              a constant true statement (`0 = 0`) says nothing about the variable
      undecidable           roots or sets could not be compared exactly / enumerated
      timeout               verification exceeded its time budget
      worker_failure        the verifier worker crashed or broke protocol
      internal_error        a verifier bug (logged); never a verdict about the student's math
    """

    UNSUPPORTED_NOTATION = "unsupported_notation"
    AMBIGUOUS_NOTATION = "ambiguous_notation"
    UNKNOWN_SYMBOL = "unknown_symbol"
    MALFORMED = "malformed_expression"
    EMPTY_STEP = "empty_step"
    MIXED_LIST = "mixed_list"
    TOO_COMPLEX = "too_complex"
    UNDEFINED_VALUE = "undefined_value"
    NOT_EQUIVALENT = "not_equivalent"
    EXTRA_ROOT = "extra_root"
    LOST_ROOT = "lost_root"
    NOT_REAL = "not_real"
    EXTRANEOUS_ROOT = "extraneous_root"
    EMPTY_DOMAIN = "empty_domain"
    GAINED_ROOTS = "gained_roots"
    NOT_AN_EQUATION = "not_an_equation"
    COMPLEX_ROOTS_DIFFER = "complex_roots_differ"
    DOMAIN_DIFFERS = "domain_differs"
    UNPROVEN = "unproven"
    MISSING_ROOTS = "missing_roots"
    CONTRADICTION = "contradiction"
    IDENTITY = "identity"
    UNDECIDABLE = "undecidable"
    TIMEOUT = "timeout"
    WORKER_FAILURE = "worker_failure"
    INTERNAL_ERROR = "internal_error"


class ParseFailure(Exception):
    """The text is outside the accepted notation; `detail` is safe to show to the student."""

    def __init__(self, detail: str, reason: Reason = Reason.MALFORMED) -> None:
        super().__init__(detail)
        self.detail = detail
        self.reason = reason
