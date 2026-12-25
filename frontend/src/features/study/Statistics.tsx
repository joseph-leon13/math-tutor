import { type Course, subjectCourse, courseFor, linkedCourse } from "./courses";
import { lazy, Suspense, useEffect, useState } from "react";
import { api, percent, failure, type Assignment, type Skill, type Study } from "./api.ts";
import { sampleSummary, fittedLine } from "./statistics.ts";
import ui from "./Study.module.css";
import styles from "./Statistics.module.css";

const Walkthrough = lazy(() => import("../guides/Worked"));
type Lesson = {
  principle: string;
  condition: string;
  example: string;
  challenge: string;
  explanation: string;
  experiment: string;
};
type Props = {
  track: Course;
  go: (tab: string) => void;
  read: (subject: string) => void;
  board: Study;
  start: (plan: Assignment[]) => void;
};
const short = (n: number) => Number(n.toFixed(2));
function Explore({ id }: { id: string }) {
  const [last, setLast] = useState(10);
  const line = ["stats.correlation", "stats.slope", "stats.residuals", "stats.r_squared"].includes(
    id,
  );
  const sampling = ["stats.stderr", "stats.clt", "stats.ci", "stats.null_test"].includes(id);
  const { mean, median, sd, sample, variance } = sampleSummary(last);
  const fit = fittedLine(last);
  if (
    !line &&
    !sampling &&
    !["stats.mean", "stats.median", "stats.variance", "stats.sd", "stats.zscore"].includes(id)
  )
    return null;
  const size = last ** 2;
  const se = 12 / last;
  const x = (v: number) => 24 + v * 25;
  const y = (v: number) => 132 - v * 7;
  return (
    <section className={styles.explore}>
      <strong>
        {line
          ? "Move one observation"
          : sampling
            ? "How does sample size affect precision?"
            : "How much can one observation change?"}
      </strong>
      {sampling ? (
        <>
          <p>
            Independent draws from a normal population with SD 12. Compare the sampling distribution
            of the mean to a single draw, both centered at zero.
          </p>
          <svg
            viewBox="0 0 480 134"
            role="img"
            aria-label="Sampling distribution compared with a single draw"
          >
            {[12, se].map((sigma, i) => (
              <polyline
                key={i}
                points={Array.from(
                  { length: 481 },
                  (_, j) =>
                    j +
                    "," +
                    (117 - ((96 * se) / sigma) * Math.exp(-0.5 * ((j - 240) / 6 / sigma) ** 2)),
                ).join(" ")}
                fill="none"
                stroke={i ? "var(--accent)" : "var(--muted)"}
                strokeWidth={3}
              />
            ))}
            <path d="M 10 117 H 470" stroke="var(--line2)" />
            <text x="240" y="132" textAnchor="middle" fill="currentColor">
              0
            </text>
          </svg>
          <output>
            n = {size} · Standard error = {short(se)} · 95% margin ≈ {short(1.96 * se)}
          </output>
        </>
      ) : line ? (
        <>
          <p>
            Four points stay fixed. Move the response at t = 4 and watch the fitted line change.
          </p>
          <svg
            viewBox="0 0 480 158"
            role="img"
            aria-label="Five points with regression line and final residual"
          >
            <path d="M 40 8 V 132 H 454" fill="none" stroke="var(--line2)" />
            <line
              x1="40"
              y1={y(fit.intercept)}
              x2="440"
              y2={y(fit.intercept + 4 * fit.slope)}
              stroke="var(--accent)"
              strokeWidth={3}
            />
            <line
              x1="440"
              x2="440"
              y1={y(last)}
              y2={y(last - fit.residual)}
              stroke="var(--warn)"
              strokeWidth={3}
              strokeDasharray="4 3"
            />
            {fit.ys.map((v, i) => (
              <g key={i}>
                <circle cx={40 + 100 * i} cy={y(v)} r={5} fill="currentColor" />
                <text x={40 + 100 * i} y="151" textAnchor="middle" fill="currentColor">
                  {i}
                </text>
              </g>
            ))}
          </svg>
          <output>
            Slope {short(fit.slope)} · r = {short(fit.r)} · R² = {short(fit.r ** 2)} · Residual{" "}
            {short(fit.residual)}
          </output>
        </>
      ) : (
        <>
          <p>
            Move the final value in [{sample.join(", ")}]. Predict which measure of center stays
            fixed.
          </p>
          <svg viewBox="0 0 480 92" role="img" aria-label="Sample dot plot showing the moving mean">
            <path d="M 24 62 H 454" stroke="var(--line2)" />
            <line
              x1={x(mean)}
              x2={x(mean)}
              y1={30}
              y2={66}
              stroke="var(--accent)"
              strokeWidth={3}
            />
            <text x={x(mean)} y="20" textAnchor="middle" fill="var(--accent-ink)">
              Mean {short(mean)}
            </text>
            {sample.map((v, i) => (
              <circle
                key={i}
                cx={x(v)}
                cy="49"
                r={6}
                fill={i === 4 ? "var(--accent)" : "currentColor"}
              />
            ))}
            {[0, 4, 8, 12, 16].map((t) => (
              <text key={t} x={x(t)} y="83" textAnchor="middle" fill="currentColor">
                {t}
              </text>
            ))}
          </svg>
          <output>
            Median {median} · Sample variance {short(variance)} · SD {short(sd)} · Last z ={" "}
            {short((last - mean) / sd)}
          </output>
        </>
      )}
      <label>
        {sampling ? "Sample size · " + size : "Final value · " + last}
        <input
          type="range"
          min={sampling ? 2 : 6}
          max={16}
          value={last}
          onChange={(e) => setLast(Number(e.target.value))}
        />
      </label>
    </section>
  );
}

function Reading({ skill }: { skill: Skill }) {
  const [lesson, setLesson] = useState<Lesson>();
  const [error, setError] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    api<Lesson>("courses/lessons/" + skill.id, undefined, controller.signal)
      .then(setLesson)
      .catch((e) => {
        if (!controller.signal.aborted) setError(failure(e));
      });
    return () => controller.abort();
  }, [skill.id]);
  if (error) return <div role="alert">{error}</div>;
  if (!lesson) return <p>Opening lesson…</p>;
  return (
    <>
      <p className={styles.lead}>{lesson.principle}</p>
      <p>{lesson.condition}</p>
      <section className={ui.notice}>
        <small>Worked example</small>
        <p>{lesson.example}</p>
      </section>
      {courseFor(skill.id)?.id === "stats" ? (
        <Explore id={skill.id} />
      ) : (
        <Suspense fallback={<p>Loading walkthrough…</p>}>
          <Walkthrough id={skill.id} />
        </Suspense>
      )}
      <div className={ui.card}>
        <small>Check your reasoning</small>
        <strong>{lesson.challenge}</strong>
        <details>
          <summary>Show explanation</summary>
          <p>{lesson.explanation}</p>
        </details>
      </div>
      <p>
        <b>Python experiment · </b>
        {lesson.experiment}
      </p>
    </>
  );
}

export function CourseView({ board, start, track, read, go }: Props) {
  const storageKey = track.storage;
  useEffect(() => {
    const url = new URL(location.href);
    if (linkedCourse(url)) {
      url.searchParams.delete("course");
      history.replaceState(history.state, "", url);
    }
  }, []);
  const course = board.skills
    .filter((s) => (courseFor(s.id) ?? subjectCourse(s.subject)).id === track.id)
    .sort((a, b) => Number(!!courseFor(b.id)) - Number(!!courseFor(a.id)));
  const [id, setId] = useState(() => sessionStorage.getItem(storageKey));
  const [difficulty, setDifficulty] = useState(1);
  const current = course.find((s) => s.id === id);
  const nextOpen = course.find((s) => s.unlocked && !s.mastered);
  const skill = current ?? nextOpen ?? course[0];
  if (!skill) return <p>{track.title} lessons unavailable. Reconnect to the updated tutor.</p>;
  const index = course.indexOf(skill);
  const mastered = course.filter((s) => s.mastered).length;
  const placement =
    board.course_placements?.[track.id] ??
    (course.some((s) => s.id === board.placement_id) ? board.placement_id : null);
  function prerequisite(s: Skill) {
    if (course.includes(s)) return choose(s.id);
    const target = courseFor(s.id) ?? subjectCourse(s.subject);
    sessionStorage.setItem(target.storage, s.id);
    go(target.tab);
  }
  function choose(next: string) {
    setId(next);
    sessionStorage.setItem(storageKey, next);
    document.querySelector("main")?.scrollTo({ top: 0 });
  }
  return (
    <div className={styles.course}>
      <aside className={ui.card}>
        <div className={ui.between}>
          <h2>{track.title}</h2>
          <small>
            {mastered} / {course.length} mastered
          </small>
        </div>
        <progress value={mastered} max={course.length} />
        <label>
          Course outline
          <select value={skill.id} onChange={(e) => choose(e.target.value)}>
            {course.map((s, i) => (
              <option key={s.id} value={s.id}>
                {i + 1}. {s.title}
                {s.mastered ? " ✓" : ""}
              </option>
            ))}
          </select>
        </label>
        <div className={styles.outline}>
          {course.map((s, i) => (
            <button aria-pressed={s.id === skill.id} key={s.id} onClick={() => choose(s.id)}>
              <span>{i + 1}</span>
              {s.title}
              <span>{s.mastered ? "✓" : s.unlocked ? "●" : ""}</span>
            </button>
          ))}
        </div>
        {placement && (
          <button
            onClick={() => start([{ skill_id: placement, mode: "placement", difficulty: 1 }])}
          >
            {track.title} placement →
          </button>
        )}
      </aside>
      <article data-topic={track.title + " · " + skill.title} className={ui.card}>
        <div className={ui.between}>
          <small>
            Lesson {index + 1} of {course.length} ·{" "}
            {["Foundations", "Graduate bridge", "Frontier"][skill.tier - 1]}
          </small>
          <div className={ui.row}>
            <button disabled={!index} onClick={() => choose(course[index - 1]!.id)}>
              Previous
            </button>
            <button
              disabled={index === course.length - 1}
              onClick={() => choose(course[index + 1]!.id)}
            >
              Next lesson →
            </button>
          </div>
        </div>
        <h1>{skill.title}</h1>
        {skill.unlocked && (
          <small>
            {skill.mastered
              ? "Mastered"
              : skill.mastery
                ? "Latest score · " + percent(skill.mastery)
                : "Ready to practice"}
          </small>
        )}
        {skill.unlocked ? (
          <div className={ui.row}>
            <select
              aria-label={track.title + " difficulty"}
              value={difficulty}
              onChange={(e) => setDifficulty(Number(e.target.value))}
            >
              <option value={1}>Warm-up</option>
              <option value={2}>Standard</option>
              <option value={3}>Stretch</option>
            </select>
            <button
              className={ui.primary}
              onClick={() =>
                start([
                  {
                    skill_id: skill.id,
                    mode: board.review_ids.includes(skill.id) ? "review" : "practice",
                    difficulty,
                  },
                ])
              }
            >
              Practice with tutor →
            </button>
          </div>
        ) : (
          <div className={ui.row}>
            Unlock practice by mastering{" "}
            {skill.needs
              .map((k) => board.skills.find((s) => s.id === k))
              .map(
                (s) =>
                  s &&
                  !s.mastered && (
                    <button key={s.id} onClick={() => prerequisite(s)}>
                      {s.title}
                    </button>
                  ),
              )}
          </div>
        )}
        <button onClick={() => read(skill.subject)}>
          Read the {skill.subject === "Statistical learning" ? skill.subject : track.title} guide →
        </button>
        <Reading key={skill.id} skill={skill} />
      </article>
    </div>
  );
}
