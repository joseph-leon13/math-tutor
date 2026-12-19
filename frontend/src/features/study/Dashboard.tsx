import { courseFor, courses, courseForTab, subjectCourse } from "./courses";
import { linkedGuide } from "../guides/links";
import { lazy, Suspense, useEffect, useState } from "react";
import { api, failure, percent, type Assignment, type Study, type Skill } from "./api.ts";
import { Backup } from "../notebook/storage/InkBackup.tsx";
import { Labs } from "../labs/Labs.tsx";
import { CourseView } from "./Statistics.tsx";
import { Seminar } from "./Seminar.tsx";
import ui from "./Study.module.css";

const Guides = lazy(() => import("../guides/Guides"));
export const tabs = [
  "Home",
  "Guides",
  ...courses.map((c) => c.tab),
  "Drills",
  "Notebooks",
  "Review",
  "Labs",
  "Seminar",
];
type Props = {
  theme: import("../theme/useTheme.ts").Theme;
  onPending: (pending: boolean) => void;
  ocrHost: string | null;
  board: Study;
  tab: string;
  go: (tab: string) => void;
  start: (plan: Assignment[], timed?: boolean) => void;
  resume: (id: string) => void;
};
const date = (iso: string) =>
  new Date(iso).toLocaleDateString(undefined, { month: "short", day: "numeric", year: "numeric" });
const assignment = (skill_id: string): Assignment => ({
  skill_id,
  difficulty: 1,
  mode: "practice",
});

function Archive({ resume, board }: { resume: Props["resume"]; board: Study }) {
  const [offset, setOffset] = useState(0);
  const [page, setPage] = useState<{ items: Study["recent"]; total: number }>();
  const [error, setError] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    api<{ items: Study["recent"]; total: number }>(
      "sessions?limit=20&offset=" + offset,
      undefined,
      controller.signal,
    )
      .then(setPage)
      .catch((e) => {
        if (!controller.signal.aborted) setError(failure(e));
      });
    return () => controller.abort();
  }, [offset]);
  return (
    <>
      <div className={ui.row}>
        <h1>Notebooks</h1>
        <button onClick={() => resume("scratch")}>Open scratch pages</button>
      </div>
      <Backup />
      {error && <div role="alert">{error}</div>}
      <div className={ui.grid}>
        {page?.items.map((entry) => (
          <button className={ui.card} key={entry.id} onClick={() => resume(entry.id)}>
            <small>{new Date(entry.started_at).toLocaleString()}</small>
            <strong>{board.skills.find((s) => s.id === entry.skill_id)?.title}</strong>Resume →
          </button>
        ))}
      </div>
      {page && (
        <div className={ui.row}>
          <button disabled={!offset} onClick={() => setOffset(offset - 20)}>
            Previous
          </button>
          <span>{page.total} notebooks</span>
          <button disabled={offset + 20 >= page.total} onClick={() => setOffset(offset + 20)}>
            Next
          </button>
        </div>
      )}
    </>
  );
}

export function Dashboard({ board, tab, go, start, resume, theme, onPending, ocrHost }: Props) {
  const [reading, setReading] = useState(() => linkedGuide(new URL(location.href)));
  function read(subject?: string) {
    setReading(subject);
    go("Guides");
  }
  const course = courseForTab(tab);
  useEffect(() => {
    document.querySelector("main")?.scrollTo(0, 0);
  }, [tab]);
  const byId = (id: string) => board.skills.find((s) => s.id === id);
  const open = board.skills.filter((skill) => skill.unlocked && !courseFor(skill.id));
  const suggested = [
    ...new Set([
      ...board.review_ids,
      ...open.filter((s) => !s.mastered).map((s) => s.id),
      ...open.map((s) => s.id),
    ]),
  ].slice(0, 3);
  const [picked, setPicked] = useState(suggested);
  const [difficulty, setDifficulty] = useState(1);
  const [work, setWork] = useState("Guide");
  const [tier, setTier] = useState(1);
  const due = board.review_ids;
  const next = due[0] ?? suggested[0];
  const selected = board.skills.filter((s) => s.tier === tier);
  const groups = Array.from(new Set(selected.map((s) => s.subject)));
  const placement = board.placement_id;
  const plan = (ids: string[]) =>
    ids.map((id) => ({
      ...assignment(id),
      difficulty,
      mode: due.includes(id) ? ("review" as const) : ("practice" as const),
    }));
  const pick = (skill: Skill) => {
    setPicked([skill.id]);
    go("Drills");
  };
  const title = (id: string) => byId(id)?.title ?? id;
  const reviews = (
    <section className={ui.card}>
      <small>Spaced review · {due.length} due</small>
      {!due.length && <p>No reviews due. Your next review is scheduled after a graded attempt.</p>}
      {board.skills
        .filter((s) => s.due_at)
        .sort((a, b) => a.due_at!.localeCompare(b.due_at!))
        .map((skill) => (
          <button
            key={skill.id}
            disabled={!skill.unlocked}
            onClick={() => start([{ ...assignment(skill.id), mode: "review" }])}
          >
            {skill.title} · {due.includes(skill.id) ? "Due now" : date(skill.due_at!)}
          </button>
        ))}
    </section>
  );
  const tiers = (
    <div className={ui.row}>
      {["Foundations", "Graduate bridge", "Frontier"].map((label, i) => (
        <button key={label} aria-pressed={tier === i + 1} onClick={() => setTier(i + 1)}>
          {label}
        </button>
      ))}
    </div>
  );
  return (
    <main className={ui.dashboard}>
      {tab === "Guides" && (
        <Suspense fallback={<p>Opening guides…</p>}>
          <Guides onChoose={setReading} subject={reading} board={board} start={start} go={go} />
        </Suspense>
      )}
      {course && (
        <CourseView
          key={course.id}
          track={course}
          board={board}
          start={start}
          read={read}
          go={go}
        />
      )}
      {tab === "Labs" && <Labs theme={theme} onPending={onPending} ocrHost={ocrHost} />}
      {tab === "Home" && (
        <div className={ui.layout}>
          <div className={ui.stack}>
            <small>
              {new Date().toLocaleDateString(undefined, {
                weekday: "long",
                month: "long",
                day: "numeric",
              })}
            </small>
            <h1>{next ? title(next) : "Mastery map"}</h1>
            <div className={ui.row}>
              {placement && (
                <button
                  className={ui.primary}
                  onClick={() => start([{ ...assignment(placement), mode: "placement" }])}
                >
                  {board.recent.length ? "Continue placement" : "Find my starting point"}
                </button>
              )}
              <button onClick={() => read()}>Read a guide</button>

              <button onClick={() => go("Drills")}>Plan a 30-minute drill →</button>
              {courses.map((c) => (
                <button key={c.id} onClick={() => go(c.tab)}>
                  {c.title} course →
                </button>
              ))}
              <button onClick={() => resume("scratch")}>Scratch notebook</button>
            </div>
            <p>
              Pass twice at 80% or above at least 24 hours apart to unlock the next skill. Placement
              uses two clean attempts at increasing difficulty.
            </p>
            <div className={ui.row}>
              <h2>Mastery map</h2>
              {tiers}
            </div>
            <div className={ui.grid}>
              {groups.map((subject) => {
                const skills = selected.filter((s) => s.subject === subject);
                const related = courseFor(skills[0]?.id) ?? subjectCourse(subject);
                const buttons = skills.map((s) => (
                  <button
                    key={s.id}
                    className={ui.skill}
                    disabled={!s.unlocked}
                    onClick={() => pick(s)}
                  >
                    <span className={ui.between}>
                      {s.title}
                      <span>{s.mastered ? "✓" : s.unlocked ? percent(s.mastery) : "Locked"}</span>
                    </span>
                    <progress max={1} value={s.mastery} />
                    {!s.unlocked && (
                      <span>
                        Needs{" "}
                        {s.needs
                          .filter((id) => !byId(id)?.mastered)
                          .map(title)
                          .join(", ")}
                      </span>
                    )}
                  </button>
                ));
                function openCourse() {
                  if (related.id === "stats") {
                    const previous = sessionStorage.getItem(related.storage);
                    if (!skills.some((s) => s.id === previous)) {
                      const ordered = [...skills].sort(
                        (a, b) => Number(!!courseFor(b.id)) - Number(!!courseFor(a.id)),
                      );
                      const focus = ordered.find((s) => s.unlocked && !s.mastered) ?? ordered[0]!;
                      sessionStorage.setItem(related.storage, focus.id);
                    }
                  }
                  go(related.tab);
                }
                return (
                  <section key={subject} className={ui.card}>
                    <div className={ui.between}>
                      <strong>{subject}</strong>
                      <strong>
                        {percent(skills.reduce((v, s) => v + s.mastery, 0) / skills.length)}
                      </strong>
                    </div>

                    <button className={ui.primary} onClick={openCourse}>
                      Open course →
                    </button>
                    <button onClick={() => read(subject)}>Read guide →</button>
                    {buttons.slice(0, 4)}
                    {buttons.length > 4 && (
                      <details>
                        <summary>Show {buttons.length - 4} more skills</summary>
                        <div className={ui.stack}>{buttons.slice(4)}</div>
                      </details>
                    )}
                  </section>
                );
              })}
            </div>
            <div className={ui.between}>
              <h2>Recent notebooks</h2>
              <button onClick={() => go("Notebooks")}>All notebooks →</button>
            </div>
            <div className={ui.grid}>
              {board.recent.slice(0, 4).map((entry) => (
                <button className={ui.card} key={entry.id} onClick={() => resume(entry.id)}>
                  <strong>{title(entry.skill_id)}</strong>
                  {new Date(entry.started_at).toLocaleString()}
                </button>
              ))}
            </div>
          </div>
          <aside className={ui.stack}>
            {reviews}
            <section className={ui.card}>
              <small>Last 7 days</small>
              <h2>{board.weekly_minutes} of 150 minutes</h2>
              <progress value={board.weekly_minutes} max={150} />
              <p>
                {board.skills.filter((s) => s.mastered).length} of {board.skills.length} skills
                mastered
              </p>
            </section>
            <section className={ui.card}>
              <small>Mini qualifying exam</small>
              <p>Three less recent topics every five weeks. Use ink and code without hints.</p>
              {board.exam_ids.length > 0 && (
                <button onClick={() => go("Review")}>Exam available</button>
              )}
            </section>
          </aside>
        </div>
      )}
      {tab === "Drills" && (
        <div className={ui.layout}>
          <div className={ui.stack}>
            <h1>Build a drill</h1>
            {tiers}
            <div className={ui.grid}>
              {groups.map((subject) => (
                <section key={subject} className={ui.card}>
                  <strong>{subject}</strong>
                  {selected
                    .filter((s) => s.subject === subject)
                    .map((skill) => (
                      <label className={ui.point} key={skill.id}>
                        <input
                          type="checkbox"
                          disabled={!skill.unlocked}
                          checked={picked.includes(skill.id)}
                          onChange={() =>
                            setPicked(
                              picked.includes(skill.id)
                                ? picked.filter((id) => id !== skill.id)
                                : [...picked, skill.id],
                            )
                          }
                        />
                        {skill.title}
                        {!skill.unlocked && " · locked"}
                      </label>
                    ))}
                </section>
              ))}
            </div>
          </div>
          <aside className={ui.card}>
            <small>Your 30-minute plan</small>
            {picked.map((id, i) => (
              <p key={id}>
                {Math.round((30 * i) / picked.length)}–{Math.round((30 * (i + 1)) / picked.length)}{" "}
                min · {title(id)}
              </p>
            ))}
            <label>
              Work mode
              <select value={work} onChange={(e) => setWork(e.target.value)}>
                {["Guide", "Quiz", "Explain"].map((v) => (
                  <option key={v}>{v}</option>
                ))}
              </select>
            </label>
            <label>
              Difficulty
              <select value={difficulty} onChange={(e) => setDifficulty(Number(e.target.value))}>
                <option value={1}>Warm-up</option>
                <option value={2}>Standard</option>
                <option value={3}>Stretch</option>
              </select>
            </label>
            <button
              disabled={!picked.length}
              className={ui.primary}
              onClick={() => {
                sessionStorage.setItem("voice", work);
                start(plan(picked), true);
              }}
            >
              Start drill →
            </button>
            <button onClick={() => setPicked([])}>Clear selection</button>
          </aside>
        </div>
      )}
      {tab === "Notebooks" && <Archive board={board} resume={resume} />}
      {tab === "Review" && (
        <>
          <h1>Review</h1>
          <div className={ui.columns}>
            {reviews}
            <section className={ui.card}>
              <h2>Mini qualifying exam</h2>
              {board.exam_ids.length ? (
                <>
                  <p>{board.exam_ids.map(title).join(" · ")}</p>
                  <button
                    onClick={() =>
                      start(board.exam_ids.map((id) => ({ ...assignment(id), mode: "exam" })))
                    }
                  >
                    Start exam
                  </button>
                </>
              ) : (
                <p>Available every five weeks after three skills have graded attempts.</p>
              )}
            </section>
          </div>
        </>
      )}
      {tab === "Seminar" &&
        (board.seminar_unlocked ? (
          <Seminar />
        ) : (
          <section className={ui.card}>
            <h1>Seminar</h1>
            <p>
              Master one graduate bridge skill to unlock paper deconstruction and a monthly
              reproduction experiment.
            </p>
            <button
              onClick={() => {
                setTier(2);
                go("Home");
              }}
            >
              View graduate bridge
            </button>
          </section>
        ))}
    </main>
  );
}
