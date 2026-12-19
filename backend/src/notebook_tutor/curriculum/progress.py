"""Assess completion separately from mathematical correctness and schedule reviews."""

from datetime import datetime

from fsrs import Card, Rating, Scheduler

from notebook_tutor.schemas.check import StepOut
from notebook_tutor.schemas.study import Session
from notebook_tutor.verifier import ProblemKind, Verdict
from notebook_tutor.verifier.latex import Kind, ReadContext, tokenize
from notebook_tutor.verifier.parse import _label_order, split_top_level, vocabulary

PASS = 0.8
WEIGHTS = {"claim": 0.05, "code": 0.2, "defense1": 0.1, "defense2": 0.1}
SCHEDULER = Scheduler(enable_fuzzing=False, learning_steps=())


def final_answer(session: Session, step: StepOut) -> bool:
    """Only use the token shapes of *already verified* steps.

    SymPy accepts correct intermediate equations and restatements. Require a solved
    form for equations, and the requested derivative or antiderivative for calculus.
    """
    if step.verdict != Verdict.CORRECT or step.pending_derivative:
        return False
    tokens = tokenize(step.latex)
    if session.problem.kind == ProblemKind.SOLVE:
        # A complete solution isolates x on one side in each component.
        # The verifier has already rejected any mixed list of roots and equations.
        for i, token in enumerate(tokens):
            if token.text != session.problem.variable:
                continue
            if i == len(tokens) - 1 and i > 0 and tokens[i - 1].kind == Kind.EQUALS:
                return not any(t.text == session.problem.variable for t in tokens[:i])
            if i > 0 and tokens[i - 1].kind not in (Kind.COMMA, Kind.OR):
                return False
            if i + 1 == len(tokens) or tokens[i + 1].kind not in (Kind.EQUALS, Kind.UNDERSCORE):
                return False
        return True
    # Reuse the reader's label grammar without running any symbolic work
    # outside the verifier sandbox. An unlabeled equality is a chain.
    sides = split_top_level(tokens, Kind.EQUALS)
    if len(sides) == 1 or not sides[0]:
        return True
    name = session.problem.variable
    context = ReadContext(name, letters=vocabulary(tokenize(session.problem.expression), name))
    order = _label_order(sides[0], context)
    if order is None:
        return True
    if session.problem.kind == ProblemKind.INTEGRATE:
        return sides[0][0].text.isupper()
    if session.problem.kind == ProblemKind.DIFFERENTIATE:
        return order == 1
    return True


def grade(session: Session, misses: int) -> float:
    """A missed derivation cannot be compensated by assertions or rubric credit."""
    if session.mode == "exam" and session.phases.get("code") != 1:
        return 0
    if not any(final_answer(session, s) for s in session.steps):
        return 0
    ink = max(0, 1 - 0.25 * misses)
    earned = 0.55 * ink
    possible = 0.55
    for phase, score in session.phases.items():
        earned += score * WEIGHTS[phase]
        possible += WEIGHTS[phase]
    return round(min(ink, earned / possible) * (1 - 0.25 * session.hint_level), 4)


def review(previous: str | None, rating: Rating, now: datetime) -> Card:
    card = Card.from_json(previous) if previous else Card(due=now)
    updated, _ = SCHEDULER.review_card(card, rating, review_datetime=now)
    return updated
