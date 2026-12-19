"""Study API contracts and persistent snapshots of assigned material."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StrictBool

from notebook_tutor.schemas.check import Latex, ProblemIn, StepOut

Mode = Literal["practice", "placement", "review", "exam"]
Phase = Literal["claim", "defense1", "defense2", "code"]


COURSES = ("stats", "ml", "nn")


def course_for(skill_id: str) -> str | None:
    prefix = skill_id.partition(".")[0]
    return prefix if prefix in COURSES else None


class StartSession(BaseModel):
    model_config = ConfigDict(extra="forbid")
    skill_id: str = Field(min_length=1, max_length=100)
    mode: Mode = "practice"
    difficulty: Literal[1, 2, 3] = 1


class StepIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    latex: Latex = Field(min_length=1)
    hint_level: int = Field(default=0, ge=0, le=3, strict=True)


class PhaseIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    phase: Phase
    covered: list[StrictBool] = Field(min_length=1, max_length=12)
    answer: str = Field(min_length=1, max_length=16000)


class PhaseOut(BaseModel):
    score: float


class Hint(BaseModel):
    hint_level: int
    hint: str


class Question(BaseModel):
    question: str
    points: list[str]


class Cell(BaseModel):
    starter: str
    tests: str


class StudyStep(StepOut):
    is_final: bool = False


class PlacementView(StartSession):
    id: UUID
    started_at: datetime
    title: str
    prompt: str
    problem: ProblemIn
    hints: list[str]
    hint_level: int = 0
    steps: list[StudyStep] = Field(default_factory=list)
    remediation_id: str | None = None
    phases: dict[Phase, float] = Field(default_factory=dict)


class ExamView(PlacementView):
    code: Cell


class Session(ExamView):
    @property
    def student_problem(self) -> ProblemIn:
        # Word problems store a private reference equation for the existing sandbox.
        if course_for(self.skill_id):
            return self.problem.model_copy(update={"expression": "x"})
        return self.problem

    concept: str
    example: str
    claim: Question
    defense: list[Question]


type SessionView = Session | ExamView | PlacementView


class SkillProgress(BaseModel):
    id: str
    title: str
    tier: int
    subject: str
    needs: list[str]
    mastery: float
    unlocked: bool
    mastered: bool
    due_at: datetime | None


class Recent(BaseModel):
    id: UUID
    skill_id: str
    started_at: datetime


class Study(BaseModel):
    skills: list[SkillProgress]
    weekly_minutes: int
    review_ids: list[str]
    placement_id: str | None
    statistics_placement_id: str | None
    course_placements: dict[str, str | None]
    exam_ids: list[str]
    seminar_unlocked: bool
    recent: list[Recent]


class SessionPage(BaseModel):
    items: list[Recent]
    total: int


class LessonPreview(BaseModel):
    id: str
    principle: str
    condition: str
    example: str
    challenge: str
    explanation: str
    experiment: str
