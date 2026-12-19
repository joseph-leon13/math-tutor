"""Study resources. Grade only the submitted step against the stored assignment."""

import asyncio
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from notebook_tutor.api.deps import CheckRunnerDep, PolicyDep, SettingsDep
from notebook_tutor.core.exceptions import InvalidProblemRequestError, NotFoundError
from notebook_tutor.curriculum.catalog import CATALOG, experiment_tests
from notebook_tutor.curriculum.progress import final_answer
from notebook_tutor.curriculum.stats_model import StatisticsLesson
from notebook_tutor.db import study
from notebook_tutor.schemas.check import StepOut
from notebook_tutor.schemas.study import (
    ExamView,
    Hint,
    LessonPreview,
    PhaseIn,
    PhaseOut,
    PlacementView,
    Session,
    SessionPage,
    SessionView,
    StartSession,
    StepIn,
    Study,
    StudyStep,
    course_for,
)
from notebook_tutor.verifier import InvalidProblemError, Problem

router = APIRouter(tags=["study"])


@router.get("/study")
def dashboard(settings: SettingsDep) -> Study:
    return study.dashboard(settings.database_path)


@router.get("/statistics/lessons/{skill_id}")
def lesson_preview(skill_id: str) -> LessonPreview:
    skill = CATALOG.get(skill_id)
    if not isinstance(skill, StatisticsLesson):
        raise NotFoundError("Unknown statistics lesson")
    return course_lesson(skill_id)


@router.get("/courses/lessons/{skill_id}")
def course_lesson(skill_id: str) -> LessonPreview:
    skill = CATALOG.get(skill_id)
    if skill is None:
        raise NotFoundError("Unknown course lesson")
    return LessonPreview(**{field: getattr(skill, field) for field in LessonPreview.model_fields})


def _visible_step(session: Session, step: StepOut) -> StudyStep:
    step = StudyStep(**step.model_dump(exclude={"is_final"}), is_final=final_answer(session, step))
    # An equivalent unsolved equation can have its entire root set in parsed_latex.
    if session.mode in {"exam", "placement"} or course_for(session.skill_id):
        return step.model_copy(
            update={
                "parsed_latex": None,
                "parsed_srepr": None,
                "detail": "",
                "counterexample": None,
            }
        )
    return step


def _visible(session: Session) -> SessionView:
    if session.mode in {"exam", "placement"}:
        view = ExamView if session.mode == "exam" else PlacementView
        exposed = session.model_dump(include=set(view.model_fields))
        exposed.update(
            problem=session.student_problem,
            hints=[],
            hint_level=0,
            steps=[_visible_step(session, t) for t in session.steps],
        )
        if session.mode == "exam":
            exposed["code"]["tests"] = experiment_tests(CATALOG[session.skill_id])
        return view.model_validate(exposed)
    return session.model_copy(
        update={
            "problem": session.student_problem,
            "hints": session.hints[: session.hint_level],
            "steps": [_visible_step(session, t) for t in session.steps],
        }
    )


@router.post("/sessions", status_code=201)
async def start(request: StartSession, settings: SettingsDep, policy: PolicyDep) -> SessionView:
    session = await asyncio.to_thread(study.start_session, settings.database_path, request)
    policy.begin_problem()
    return _visible(session)


@router.get("/sessions/{session_id}")
def get_session(session_id: UUID, settings: SettingsDep) -> SessionView:
    return _visible(study.get_session(settings.database_path, session_id))


@router.post("/sessions/{session_id}/end", status_code=204)
async def end(session_id: UUID, settings: SettingsDep, policy: PolicyDep) -> None:
    await asyncio.to_thread(study.end_session, settings.database_path, session_id)
    policy.problem_completed()


@router.post("/sessions/{session_id}/steps")
async def grade(
    session_id: UUID, request: StepIn, settings: SettingsDep, runner: CheckRunnerDep
) -> StudyStep:
    session = await asyncio.to_thread(study.get_session, settings.database_path, session_id)
    try:
        checked = await runner.run(Problem(**session.problem.model_dump()), [request.latex])
    except InvalidProblemError as exc:
        raise InvalidProblemRequestError(str(exc)) from exc
    step = StudyStep.from_domain(checked.steps[0])
    recorded = await asyncio.to_thread(
        study.record_step, settings.database_path, session_id, step, request.hint_level
    )
    return _visible_step(session, recorded)


@router.post("/sessions/{session_id}/phases")
def submit(session_id: UUID, request: PhaseIn, settings: SettingsDep) -> PhaseOut:
    return study.record_phase(settings.database_path, session_id, request)


@router.post("/sessions/{session_id}/hints")
def hint(session_id: UUID, settings: SettingsDep) -> Hint:
    return study.next_hint(settings.database_path, session_id)


@router.get("/sessions")
def sessions(
    settings: SettingsDep,
    offset: Annotated[int, Query(ge=0, le=2**63 - 1)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> SessionPage:
    return study.list_sessions(settings.database_path, offset, limit)
