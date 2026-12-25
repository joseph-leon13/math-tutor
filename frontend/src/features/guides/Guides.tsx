import { Worked } from "./Worked";
import { courseFor, subjectCourse } from "../study/courses";
import { linkedGuide } from "./links";
import { neural } from "./neural";
import { useState, useLayoutEffect, useRef } from "react";

import type { Study, Assignment } from "../study/api";

import { library, lookup, entries } from "./library";
import type { Guide, Chapter } from "./types";
import { ml } from "./ml";
import ui from "../study/Study.module.css";
import styles from "./Guides.module.css";
const mark = "notebook-tutor-reading";
function restore(subject?: string) {
  try {
    const saved = JSON.parse(localStorage.getItem(mark) ?? "null");
    const guide = library.find((g) => g.subject === (subject ?? saved?.subject)) ?? library[0]!;
    return {
      guide,
      chapter:
        guide.chapters.find((c) => guide.subject === saved?.subject && c.title === saved?.title) ??
        guide.chapters[0]!,
    };
  } catch {
    return { guide: library.find((g) => g.subject === subject) ?? library[0]!, chapter: undefined };
  }
}
type Props = {
  onChoose: (subject: string) => void;
  subject?: string;
  board: Study;
  go: (tab: string) => void;
  start: (plan: Assignment[]) => void;
};
export default function Guides({ onChoose, subject, board, start, go }: Props) {
  const [page, setPage] = useState(() => restore(subject));
  const guide = page.guide,
    chapter = page.chapter ?? guide.chapters[0]!;
  const [query, search] = useState("");
  const [glossary, show] = useState(false);

  const root = useRef<HTMLDivElement>(null);
  const position = guide.chapters.indexOf(chapter);
  const course = courseFor(chapter.skill) ?? subjectCourse(guide.subject);
  const practice = board.skills.find((s) => s.id === chapter.skill);
  const choose = (g: Guide, c: Chapter = g.chapters[0]!) => {
    onChoose(g.subject);
    show(false);
    search("");
    setPage({ guide: g, chapter: c });
  };
  useLayoutEffect(() => {
    const url = new URL(location.href);
    if (linkedGuide(url)) {
      url.searchParams.delete("guide");
      history.replaceState(history.state, "", url);
    }
    root.current?.closest("main")?.scrollTo(0, 0);
    root.current?.querySelector("[aria-current=step]")?.scrollIntoView({ block: "nearest" });
    try {
      localStorage.setItem(mark, JSON.stringify({ subject: guide.subject, title: chapter.title }));
    } catch (error) {
      console.warn("Unable to save the guide bookmark", error);
    }
  }, [guide, chapter, glossary]);
  const results = glossary ? lookup(query) : [];
  return (
    <div ref={root} className={styles.reader}>
      <aside className={ui.card}>
        <div className={ui.between}>
          <h2>Guides</h2>
          <button aria-pressed={glossary} onClick={() => show(!glossary)}>
            {glossary ? "Back to reading" : "Glossary"}
          </button>
        </div>
        <label>
          Subject
          <select
            value={guide.subject}
            onChange={(e) => choose(library.find((g) => g.subject === e.target.value)!)}
          >
            {library.map((g) => (
              <option key={g.subject}>{g.subject}</option>
            ))}
          </select>
        </label>
        <p>{guide.intro}</p>
        <label className={styles.mobile}>
          Chapter
          <select
            value={position}
            onChange={(e) => choose(guide, guide.chapters[Number(e.target.value)]!)}
          >
            {guide.chapters.map((c, i) => (
              <option key={c.title} value={i}>
                {i + 1}. {c.title}
              </option>
            ))}
          </select>
        </label>
        <div className={styles.list}>
          {guide.chapters.map((c, i) => (
            <button
              key={c.title}
              aria-current={c === chapter ? "step" : undefined}
              onClick={() => choose(guide, c)}
            >
              <span>{i + 1}</span>
              {c.title}
            </button>
          ))}
        </div>
        {guide !== ml && <button onClick={() => choose(ml)}>Data science &amp; ML →</button>}
        {guide === ml && <button onClick={() => choose(neural)}>Neural networks →</button>}
      </aside>
      {glossary ? (
        <article className={ui.card}>
          <small>All subjects · {entries.length} entries</small>
          <h1>Glossary</h1>
          <input
            aria-label="Search glossary"
            type="search"
            placeholder="Search terms, symbols or definitions"
            value={query}
            onChange={(e) => search(e.target.value)}
          />
          <p>
            {results.length
              ? results.length + " matches"
              : "No matches. Try a shorter word or symbol."}
          </p>
          {results.map(({ term, definition, guide: g, chapter: c }) => (
            <div className={styles.entry} key={g.subject + c.title + term}>
              <strong>{term}</strong>
              <p>{definition}</p>
              <button onClick={() => choose(g, c)}>
                {g.subject} · {c.title} →
              </button>
            </div>
          ))}
        </article>
      ) : (
        <article
          data-topic={guide.subject + " · " + chapter.title}
          className={ui.card}
          key={guide.subject + chapter.title}
        >
          <div className={ui.between}>
            <small>
              {guide.subject} · {position + 1} / {guide.chapters.length}
            </small>
            <button onClick={() => show(true)}>Look up a term</button>
          </div>
          <h1>{chapter.title}</h1>
          <p>Select text or tap a formula to explore it with the tutor.</p>
          <Worked chapter={chapter} />
          {practice?.unlocked ? (
            <button
              onClick={() => start([{ skill_id: practice.id, difficulty: 1, mode: "practice" }])}
            >
              Practice · {practice.title} →
            </button>
          ) : (
            practice && (
              <p>
                Practice unlocks after{" "}
                {practice.needs
                  .map((id) => board.skills.find((s) => s.id === id))
                  .filter((s) => !s?.mastered)
                  .map((s) => s?.title)
                  .join(", ")}
                .
              </p>
            )
          )}
          <button
            onClick={() => {
              if (chapter.skill) sessionStorage.setItem(course.storage, chapter.skill);
              go(course.tab);
            }}
          >
            Open {course.title} course →
          </button>
          <div className={ui.between}>
            <button
              disabled={!position}
              onClick={() => choose(guide, guide.chapters[position - 1])}
            >
              ← Previous
            </button>
            {position + 1 < guide.chapters.length ? (
              <button
                className={ui.primary}
                onClick={() => choose(guide, guide.chapters[position + 1])}
              >
                Next chapter →
              </button>
            ) : (
              <button onClick={() => go("Home")}>Return home</button>
            )}
          </div>
        </article>
      )}
    </div>
  );
}
