"""Fixed practice exercises, independent of study sessions and mastery."""

from typing import Annotated

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from notebook_tutor.core.exceptions import InvalidRequestError, NotFoundError
from notebook_tutor.labs import EXERCISES, Exercise, check
from notebook_tutor.labs.handwriting import read_answer

router = APIRouter(prefix="/labs", tags=["labs"])


Cell = Annotated[str, StringConstraints(min_length=1, max_length=24)]
Row = Annotated[list[Cell], Field(min_length=1, max_length=6)]


class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cells: Annotated[list[Row], Field(min_length=1, max_length=3)]


class InkAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    latex: str = Field(min_length=1, max_length=500)


class Feedback(BaseModel):
    correct: bool
    message: str


@router.get("")
def list_labs() -> list[Exercise]:
    return list(EXERCISES.values())


@router.post("/{exercise_id}/checks")
def check_lab(exercise_id: str, answer: Answer | InkAnswer) -> Feedback:
    exercise = EXERCISES.get(exercise_id)
    if exercise is None:
        raise NotFoundError("Unknown lab exercise.")
    try:
        cells = (
            answer.cells
            if isinstance(answer, Answer)
            else read_answer(
                answer.latex, rows=exercise.rows, columns=exercise.columns, svd=exercise.id == "svd"
            )
        )
        correct = check(exercise, cells)
    except ValueError as error:
        raise InvalidRequestError(str(error)) from error
    success = "The confirmed reading matches." if isinstance(answer, InkAnswer) else "Correct."
    return Feedback(correct=correct, message=success if correct else exercise.hint)
