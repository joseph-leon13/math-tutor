import { useCallback, useEffect, useMemo, useState } from "react";
import { NotebookView } from "../notebook/components/NotebookView.tsx";
import type { LabInk } from "../ink/InkBar.tsx";
import { api, failure } from "../study/api.ts";
import study from "../study/Study.module.css";
import { Math as Formula } from "../tutor/MathText.tsx";
import styles from "./Labs.module.css";
import { answerRows } from "./answers.ts";

interface Exercise {
  id: string;
  title: string;
  category: string;
  symbolic: boolean;
  prompt: string;
  matrix: number[][] | null;
  rows: number;
  columns: number;
  decimal_places: number | null;
}
interface Feedback {
  correct: boolean;
  message: string;
}

interface Props {
  theme: string;
  ocrHost: string | null;
  onPending: (pending: boolean) => void;
}

async function checkAnswer(id: string, body: { cells: string[][] } | { latex: string }) {
  const reply = await api<Feedback>("labs/" + encodeURIComponent(id) + "/checks", body);
  if (typeof reply?.correct !== "boolean" || typeof reply.message !== "string")
    throw new Error("Unexpected grading response.");
  return reply;
}

function validExercise(item: Exercise) {
  return (
    typeof item?.id === "string" &&
    typeof item.title === "string" &&
    typeof item.category === "string" &&
    typeof item.symbolic === "boolean" &&
    typeof item.prompt === "string" &&
    Number.isInteger(item.rows) &&
    item.rows >= 1 &&
    item.rows <= 3 &&
    Number.isInteger(item.columns) &&
    item.columns >= 1 &&
    item.columns <= 6 &&
    (item.id !== "svd" || (item.rows === 2 && item.columns === 6)) &&
    (item.decimal_places === null || Number.isInteger(item.decimal_places)) &&
    (item.matrix === null ||
      (Array.isArray(item.matrix) &&
        item.matrix.every((row) => Array.isArray(row) && row.every(Number.isFinite))))
  );
}

export function Labs({ theme, ocrHost, onPending }: Props) {
  const [pending, setPending] = useState(false);
  const report = useCallback(
    (value: boolean) => {
      setPending(value);
      onPending(value);
    },
    [onPending],
  );
  const [exercises, setExercises] = useState<Exercise[]>([]);
  const [index, setIndex] = useState(0);
  const [error, setError] = useState("");
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    void api<Exercise[]>("labs", undefined, controller.signal)
      .then((list) => {
        if (!Array.isArray(list) || list.length === 0) throw new Error("No labs available.");
        if (!list.every(validExercise)) throw new Error("Unexpected lab format.");
        if (!controller.signal.aborted) setExercises(list);
      })
      .catch((cause) => {
        if (!controller.signal.aborted) setError(failure(cause));
      });
    return () => controller.abort();
  }, [retry]);
  const exercise = exercises[index];
  // The OCR review effect depends on this problem identity across rerenders.
  const lab = useMemo<LabInk | undefined>(
    () =>
      exercise
        ? {
            id: "lab-" + exercise.id,
            problem: { kind: "equivalent", expression: exercise.prompt, variable: "x" },
            submit: (latex: string) => checkAnswer(exercise.id, { latex }),
          }
        : undefined,
    [exercise],
  );
  if (error)
    return (
      <div role="alert">
        {error}{" "}
        <button
          onClick={() => {
            setError("");
            setRetry(retry + 1);
          }}
        >
          Retry
        </button>
      </div>
    );
  if (!exercise || !lab) return <p role="status">Loading labs…</p>;
  const categories = [...new Set(exercises.map((item) => item.category))];
  return (
    <div className={styles.layout}>
      <aside className={study.stack}>
        <div className={study.card}>
          <label>
            Practice labs
            <select
              value={index}
              disabled={pending}
              onChange={(e) => setIndex(Number(e.target.value))}
            >
              {categories.map((category) => (
                <optgroup key={category} label={category}>
                  {exercises.map(
                    (item, i) =>
                      item.category === category && (
                        <option value={i} key={item.id}>
                          {item.title}
                        </option>
                      ),
                  )}
                </optgroup>
              ))}
            </select>
          </label>
          <div className={study.between}>
            <small>{exercise.category}</small>
            <button disabled={pending} onClick={() => setIndex((index + 1) % exercises.length)}>
              Next exercise →
            </button>
          </div>
        </div>
        <Practice key={exercise.id} exercise={exercise} />
        <p className={styles.note}>SymPy checks these exercises separately from mastery.</p>
      </aside>
      <div className={styles.paper}>
        <NotebookView key={lab.id} theme={theme} ocrHost={ocrHost} lab={lab} onPending={report} />
      </div>
    </div>
  );
}

function Practice({ exercise }: { exercise: Exercise }) {
  const { matrix, rows, columns, decimal_places: places } = exercise;
  const groups = exercise.id === "svd" ? ["U", "Σ", "Vᵀ"] : ["Answer"];
  const width = columns / groups.length;
  const [entries, setEntries] = useState<string[]>(() => Array(rows * columns).fill(""));
  const [active, setActive] = useState(0);
  const [feedback, setFeedback] = useState<Feedback | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const edit = (index: number, value: string) => {
    setEntries(entries.map((entry, i) => (i === index ? value.slice(0, 24) : entry)));
    setFeedback(null);
    setError("");
  };
  const tap = (key: string) => {
    const value = entries[active] ?? "";
    if (key === "Next") setActive((active + 1) % entries.length);
    else edit(active, key === "Clear" ? "" : key === "⌫" ? value.slice(0, -1) : value + key);
  };
  const submit = async () => {
    setBusy(true);
    setError("");
    setFeedback(null);
    try {
      const cells = answerRows(entries, rows, columns, groups.length);
      setFeedback(await checkAnswer(exercise.id, { cells }));
    } catch (cause) {
      setError(failure(cause));
    } finally {
      setBusy(false);
    }
  };
  return (
    <section className={study.card}>
      <h2>{exercise.title}</h2>
      <p>{exercise.prompt}</p>
      {matrix && (
        <div className={study.formula}>
          <Formula
            tex={
              "A=\\begin{bmatrix}" +
              matrix.map((row) => row.join("&")).join("\\\\") +
              "\\end{bmatrix}"
            }
          />
        </div>
      )}
      <p>
        {exercise.symbolic
          ? exercise.id === "growth"
            ? "Use exponential form with braces around the exponent."
            : "Use polynomial expressions with powers on individual variables."
          : places === null
            ? "Enter exact values as integers, fractions or decimals."
            : "Round to " + places + " decimal places. Round a tie up."}
      </p>
      <p>Write one answer per page. Tap Check my work, then confirm or fix the reading.</p>
      {columns > 1 && (
        <p>
          {exercise.id === "svd" ? "Separate the three matrices with vertical bars. " : ""}Use a
          LaTeX matrix or commas between columns and semicolons between rows.
        </p>
      )}
      <details className={styles.manual}>
        <summary>Enter {columns > 1 ? "entries" : "an answer"} with the keyboard</summary>
        <form
          className={styles.exercise}
          onSubmit={(event) => {
            event.preventDefault();
            void submit();
          }}
        >
          <div className={styles.groups}>
            {groups.map((label, g) => (
              <div key={label} className={styles.group}>
                <strong>{label}</strong>
                <div
                  className={styles.grid}
                  style={{ gridTemplateColumns: "repeat(" + width + ", minmax(44px, 104px))" }}
                >
                  {Array.from({ length: rows * width }, (_, i) => {
                    const index = g * rows * width + i;
                    const name =
                      label +
                      " row " +
                      (Math.floor(i / width) + 1) +
                      " column " +
                      ((i % width) + 1);
                    return (
                      <input
                        key={index}
                        aria-label={name}
                        data-active={active === index}
                        disabled={busy}
                        inputMode={exercise.symbolic ? "text" : "none"}
                        autoComplete="off"
                        maxLength={24}
                        value={entries[index]}
                        onFocus={() => setActive(index)}
                        onChange={(e) => edit(index, e.target.value)}
                      />
                    );
                  })}
                </div>
              </div>
            ))}
          </div>
          {!exercise.symbolic && (
            <div className={styles.keys} aria-label="Number pad" role="group">
              {[
                "7",
                "8",
                "9",
                "⌫",
                "4",
                "5",
                "6",
                "/",
                "1",
                "2",
                "3",
                "-",
                "0",
                ".",
                "Clear",
                "Next",
              ].map((key) => (
                <button
                  key={key}
                  type="button"
                  aria-label={key === "⌫" ? "Backspace" : key}
                  disabled={busy || (key === "Next" && entries.length === 1)}
                  onClick={() => tap(key)}
                >
                  {key}
                </button>
              ))}
            </div>
          )}
          <div className={study.row}>
            <button
              className={study.primary}
              disabled={busy || entries.some((entry) => !entry.trim())}
            >
              {busy ? "Checking…" : "Check answer"}
            </button>
          </div>
          {error && <div role="alert">{error}</div>}
          {feedback && (
            <div
              role="status"
              className={study.step}
              data-verdict={feedback.correct ? "correct" : "incorrect"}
            >
              {feedback.correct ? feedback.message : "Try again. " + feedback.message}
            </div>
          )}
        </form>
      </details>
    </section>
  );
}
