"""One transaction per action. Network and symbolic verification happen outside SQLite."""

import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import UUID

from fsrs import Rating

from notebook_tutor.core.exceptions import InvalidRequestError, NotFoundError
from notebook_tutor.curriculum.catalog import CATALOG, SKILLS, make_session
from notebook_tutor.curriculum.progress import PASS, final_answer, grade, review
from notebook_tutor.schemas.check import StepOut
from notebook_tutor.schemas.study import (
    COURSES,
    Hint,
    PhaseIn,
    PhaseOut,
    Recent,
    Session,
    SessionPage,
    SkillProgress,
    StartSession,
    Study,
    course_for,
)
from notebook_tutor.verifier import Verdict


def utcnow() -> datetime:
    return datetime.now(UTC)


@contextmanager
def transaction(path: Path, *, write: bool = False) -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(path)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        yield db


def _load(db: sqlite3.Connection, session_id: UUID) -> Session:
    row = db.execute("SELECT snapshot FROM sessions WHERE id=?", (str(session_id),)).fetchone()
    if not row:
        raise NotFoundError(f"No session {session_id}")
    return Session.model_validate_json(row[0])


def get_session(path: Path, session_id: UUID) -> Session:
    with transaction(path) as db:
        return _load(db, session_id)


def _save(db: sqlite3.Connection, s: Session, now: datetime) -> None:
    # Estimate minutes from nearby notebook interactions. Long gaps are idle time.
    stamp = now.isoformat()
    db.execute(
        """INSERT INTO study_activity(session_id,at,seconds)
        SELECT id,?,unixepoch(?)-unixepoch(updated_at) FROM sessions
        WHERE id=? AND unixepoch(?)-unixepoch(updated_at) BETWEEN 1 AND 300""",
        (stamp, stamp, str(s.id), stamp),
    )
    db.execute(
        "UPDATE sessions SET snapshot=?, updated_at=? WHERE id=?",
        (s.model_dump_json(), stamp, str(s.id)),
    )


def _dashboard(db: sqlite3.Connection, now: datetime) -> Study:
    mastery = {row["skill_id"]: row for row in db.execute("SELECT * FROM mastery")}
    due = {
        k: datetime.fromisoformat(t)
        for k, t in db.execute("SELECT skill_id,due_at FROM review_queue ORDER BY due_at")
    }
    mastered = {k for k, r in mastery.items() if r["mastered"]}
    placement_failures = {
        r[0]
        for r in db.execute(
            "SELECT DISTINCT skill_id FROM sessions WHERE mode='placement' AND score<?", (PASS,)
        )
    }
    skills = [
        SkillProgress(
            id=s.id,
            title=s.title,
            tier=s.tier,
            subject=s.subject,
            needs=list(s.needs),
            mastery=mastery[s.id]["score"] if s.id in mastery else 0,
            unlocked=mastered.issuperset(s.needs),
            mastered=s.id in mastered,
            due_at=due.get(s.id),
        )
        for s in SKILLS
    ]
    eligible = [
        s.id
        for s in skills
        if s.unlocked and not s.mastered and s.tier == 1 and s.id not in placement_failures
    ]
    recent = [
        Recent(**dict(r))
        for r in db.execute(
            "SELECT id,skill_id,started_at FROM sessions "
            "ORDER BY updated_at DESC,rowid DESC LIMIT 8"
        )
    ]
    week = (now - timedelta(days=7)).isoformat()
    seconds = db.execute("SELECT sum(seconds) FROM study_activity WHERE at>=?", (week,)).fetchone()[
        0
    ]
    # A five-week cycle, three least recently studied skills. Keep a partial exam active.
    first = db.execute("SELECT min(started_at) FROM sessions").fetchone()[0]
    exam = []
    if first:
        elapsed = now - datetime.fromisoformat(first)
        cycle = elapsed.days // 35
        if cycle:
            since = (datetime.fromisoformat(first) + timedelta(days=35 * cycle)).isoformat()
            # Fix the three least recent skills as of cycle start. An unsuccessful
            # exam attempt must not move the topic off the list.
            candidates = [
                r[0]
                for r in db.execute(
                    """SELECT skill_id FROM sessions WHERE graded_at<?
                   GROUP BY skill_id ORDER BY max(graded_at),skill_id LIMIT 3""",
                    (since,),
                )
            ]
            if len(candidates) == 3:
                finished = {
                    r[0]
                    for r in db.execute(
                        """SELECT skill_id FROM sessions
                       WHERE mode='exam' AND started_at>=? AND score>=?
                       AND json_extract(snapshot,'$.phases.code')=1""",
                        (since, PASS),
                    )
                }
                exam = [k for k in candidates if k not in finished]
    placements = {
        course: next((k for k in eligible if course_for(k) == course), None) for course in COURSES
    }
    return Study(
        skills=skills,
        weekly_minutes=round((seconds or 0) / 60),
        review_ids=[k for k, t in due.items() if t <= now],
        placement_id=next((k for k in eligible if not course_for(k)), None),
        statistics_placement_id=placements["stats"],
        course_placements=placements,
        exam_ids=exam,
        seminar_unlocked=any(s.tier == 2 and s.mastered for s in skills),
        recent=recent,
    )


def dashboard(path: Path) -> Study:
    with transaction(path) as db:
        return _dashboard(db, utcnow())


def start_session(path: Path, request: StartSession) -> Session:
    with transaction(path, write=True) as db:
        now = utcnow()
        board = _dashboard(db, now)
        skill = request.skill_id
        if skill not in CATALOG:
            raise NotFoundError(f"Unknown skill {skill}")
        if not any(s.id == skill and s.unlocked for s in board.skills):
            raise InvalidRequestError("Complete the prerequisites first.")
        if request.mode == "placement" and skill not in {
            board.placement_id,
            *board.course_placements.values(),
        }:
            raise InvalidRequestError("Start at the next diagnostic skill.")
        if request.mode == "exam" and skill not in board.exam_ids:
            raise InvalidRequestError("This skill is not due for an exam.")
        # Re-opening a diagnostic resumes its unfinished variant. Starting extra
        # sessions must not let the student choose an easier placement problem.
        if request.mode == "placement":
            previous = db.execute(
                """SELECT snapshot FROM sessions
                WHERE mode='placement' AND skill_id=? AND graded_at IS NULL
                ORDER BY started_at DESC LIMIT 1""",
                (skill,),
            ).fetchone()
            if previous:
                return Session.model_validate_json(previous[0])
        number = db.execute(
            "SELECT count(*) FROM sessions WHERE skill_id=? AND mode=?", (skill, request.mode)
        ).fetchone()[0]
        if request.mode == "placement":
            request.difficulty = 1 if not number else 3
        s = make_session(request, number, now)
        db.execute(
            """INSERT INTO sessions(id,skill_id,mode,started_at,updated_at,snapshot)
            VALUES(?,?,?,?,?,?)""",
            (str(s.id), skill, s.mode, now.isoformat(), now.isoformat(), s.model_dump_json()),
        )
        return s


def end_session(path: Path, session_id: UUID) -> None:
    with transaction(path, write=True) as db:
        _save(db, _load(db, session_id), utcnow())


def next_hint(path: Path, session_id: UUID) -> Hint:
    with transaction(path, write=True) as db:
        s = _load(db, session_id)
        if s.hint_level >= len(s.hints):
            raise InvalidRequestError("No hints available.")
        s.hint_level += 1
        _save(db, s, utcnow())
        return Hint(hint_level=s.hint_level, hint=s.hints[s.hint_level - 1])


def _schedule(db: sqlite3.Connection, skill: str, rating: Rating, now: datetime) -> None:
    row = db.execute("SELECT card FROM review_queue WHERE skill_id=?", (skill,)).fetchone()
    card = review(row[0] if row else None, rating, now)
    db.execute(
        """INSERT INTO review_queue(skill_id,due_at,card) VALUES(?,?,?)
        ON CONFLICT(skill_id) DO UPDATE SET due_at=excluded.due_at,card=excluded.card""",
        (skill, card.due.isoformat(), card.to_json()),
    )


def _progress(
    db: sqlite3.Connection,
    s: Session,
    now: datetime,
    *,
    miss: bool = False,
    defense_miss: bool = False,
) -> None:
    session_id = str(s.id)
    skill = s.skill_id
    misses, previous = db.execute(
        "SELECT misses,score FROM sessions WHERE id=?", (session_id,)
    ).fetchone()
    misses += int(miss)
    # An exam needs both ink and code. A confirmed miss is still a review signal.
    if s.mode == "exam" and "code" not in s.phases and not misses:
        return
    score = grade(s, misses)
    if previous is None and not misses and not any(final_answer(s, step) for step in s.steps):
        if defense_miss:
            _schedule(db, skill, Rating.Again, now)
        return
    db.execute(
        """UPDATE sessions SET misses=?,score=?,
        graded_at=CASE WHEN score<? AND ?>=? THEN ? ELSE coalesce(graded_at,?) END
        WHERE id=?""",
        (misses, score, PASS, score, PASS, now.isoformat(), now.isoformat(), session_id),
    )
    if previous is None or defense_miss or (miss and misses == 1):
        _schedule(
            db, skill, Rating.Again if defense_miss or miss or score < PASS else Rating.Good, now
        )
    if misses >= 2 and CATALOG[skill].needs:
        progress = dict(db.execute("SELECT skill_id,score FROM mastery"))
        s.remediation_id = min(CATALOG[skill].needs, key=lambda k: progress.get(k, 0))
    # Two successful sessions spaced by at least a day, or two clean diagnostic problems.
    earliest, latest, diagnostics = db.execute(
        """SELECT min(graded_at),max(graded_at),
        sum(mode='placement') FROM sessions WHERE skill_id=? AND score>=?""",
        (skill, PASS),
    ).fetchone()
    mastered = bool(
        earliest
        and (
            diagnostics >= 2
            or datetime.fromisoformat(latest) - datetime.fromisoformat(earliest)
            >= timedelta(days=1)
        )
    )
    db.execute(
        """INSERT INTO mastery(skill_id,score,mastered,updated_at) VALUES(?,?,?,?)
        ON CONFLICT(skill_id) DO UPDATE SET score=excluded.score,
        mastered=excluded.mastered,updated_at=excluded.updated_at""",
        (skill, score, mastered, now.isoformat()),
    )


def record_step(path: Path, session_id: UUID, step: StepOut, hint_level: int) -> StepOut:
    with transaction(path, write=True) as db:
        now = utcnow()
        s = _load(db, session_id)
        # Only an actual hint request may advance the ladder and reveal another rung.
        if hint_level > s.hint_level:
            raise InvalidRequestError("Request a hint before reporting that level.")
        step.index = len(s.steps)
        s.steps.append(step)
        db.execute(
            """INSERT INTO attempts(problem_id,step_index,latex,verdict,hint_level,created_at)
            VALUES(?,?,?,?,?,?)""",
            (str(session_id), step.index, step.latex, step.verdict, s.hint_level, now.isoformat()),
        )
        if step.verdict == Verdict.INCORRECT or final_answer(s, step):
            _progress(db, s, now, miss=step.verdict == Verdict.INCORRECT)
        _save(db, s, now)
        return step


def record_phase(path: Path, session_id: UUID, submission: PhaseIn) -> PhaseOut:
    with transaction(path, write=True) as db:
        now = utcnow()
        s = _load(db, session_id)
        phase = submission.phase
        if s.mode == "placement":
            raise InvalidRequestError("Placement allows only ink.")
        if s.mode == "exam" and phase != "code":
            raise InvalidRequestError("Exams allow only ink and code.")
        sizes = {
            "claim": len(s.claim.points),
            "defense1": len(s.defense[0].points),
            "defense2": len(s.defense[1].points),
            "code": 1,
        }
        if len(submission.covered) != sizes[phase]:
            raise InvalidRequestError("Supply exactly one boolean per rubric point.")
        score = sum(submission.covered) / len(submission.covered)
        defense_miss = (
            phase.startswith("defense") and score < PASS and s.phases.get(phase, 1) >= PASS
        )
        s.phases[phase] = score
        db.execute(
            "INSERT INTO phase_events(session_id,submission,created_at) VALUES(?,?,?)",
            (str(session_id), submission.model_dump_json(), now.isoformat()),
        )
        _progress(db, s, now, defense_miss=defense_miss)
        _save(db, s, now)
        return PhaseOut(score=score)


def list_sessions(path: Path, offset: int, limit: int) -> SessionPage:
    with transaction(path) as db:
        rows = db.execute(
            """SELECT id,skill_id,started_at FROM sessions
               ORDER BY updated_at DESC,rowid DESC LIMIT ? OFFSET ?""",
            (limit, offset),
        )
        return SessionPage(
            items=[Recent(**dict(row)) for row in rows],
            total=db.execute("SELECT count(*) FROM sessions").fetchone()[0],
        )


def latest_experiment(path: Path, session_id: UUID) -> str:
    with transaction(path) as db:
        row = db.execute(
            """SELECT submission FROM phase_events
               WHERE session_id=? AND json_extract(submission, '$.phase')='code'
               ORDER BY id DESC LIMIT 1""",
            (str(session_id),),
        ).fetchone()
    if not row:
        raise InvalidRequestError("Run an experiment first.")
    return PhaseIn.model_validate_json(row[0]).answer
