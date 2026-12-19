import { useContext, useEffect, useMemo, useRef, useState } from "react";
import type { PageState } from "../notebook/model/history.ts";
import type { Stroke } from "../notebook/model/types.ts";
import { Math as Formula } from "../tutor/MathText.tsx";
import { StudyContext } from "../study/session.ts";
import { describeStep, checkConfirmed, readLine } from "./client.ts";
import { changedLine, readingGroups } from "./lines.ts";
import styles from "./InkBar.module.css";

import type { Mark } from "./annotations.ts";
export type LabInk = {
  id: string;
  problem: { kind: "equivalent"; expression: string; variable: "x" };
  submit: (latex: string) => Promise<{ correct: boolean; message: string }>;
};
interface Props {
  lab?: LabInk;
  onMark: (mark: Mark) => void;
  page: PageState;
  saved: boolean;
  host: string | null;
  check: number;
}

export function InkBar({ page, saved, host, check, onMark, lab }: Props) {
  const [whole, setWhole] = useState(!!lab);
  const lines = useMemo(() => readingGroups(page.strokes, whole), [page, whole]);
  const [focus, setFocus] = useState({
    page,
    index: lines.length - 1,
    revision: 0,
    pending: false,
    autoRead: false,
    previousCheck: check,
  });
  // Replace the entire review on a new snapshot. Late replies can never confirm newer ink.
  if (page !== focus.page) {
    const index = changedLine(lines, focus.page.strokes);
    setFocus({
      page,
      index: index < 0 ? lines.length - 1 : index,
      revision: focus.revision + 1,
      pending: index >= 0,
      autoRead: false,
      previousCheck: check,
    });
  } else if (focus.pending && saved && host !== null) {
    // Decide cadence after persistence. Keep an existing review through health changes.
    setFocus({ ...focus, pending: false, autoRead: host === "spark" });
  }
  const line = lines[focus.index];
  const manual = check !== focus.previousCheck;
  return (
    <section className={styles.bar} aria-label="Ink read as">
      <div className={styles.row}>
        <strong>Ink read as</strong>
        {!lab && (whole || lines.length > 1) && (
          <button
            aria-pressed={whole}
            onClick={() => {
              const groups = readingGroups(page.strokes, !whole);
              setWhole(!whole);
              setFocus({
                ...focus,
                revision: focus.revision + 1,
                index: groups.length - 1,
                pending: false,
                autoRead: false,
                previousCheck: check,
              });
            }}
          >
            {whole ? "Read by line" : "Group whole page"}
          </button>
        )}
        {lines.length > 1 && (
          <select
            aria-label="Line to read"
            value={focus.index}
            onChange={(e) =>
              setFocus({
                ...focus,
                index: Number(e.target.value),
                pending: false,
                autoRead: false,
                previousCheck: check,
                revision: focus.revision + 1,
              })
            }
          >
            {lines.map((_, i) => (
              <option key={i} value={i}>
                Line {i + 1}
              </option>
            ))}
          </select>
        )}
        {!line ? (
          "Write a line to begin."
        ) : !saved ? (
          "Waiting for local save…"
        ) : manual || focus.autoRead ? (
          <Review lab={lab} key={focus.revision + "-" + check} line={line} onMark={onMark} />
        ) : (
          <span>
            {host === "spark"
              ? "Lift the pen or tap Check to read this line."
              : "Tap Check to read this line."}
          </span>
        )}
      </div>
    </section>
  );
}

function Review({ line, onMark, lab }: { lab?: LabInk; line: Stroke[]; onMark: Props["onMark"] }) {
  const study = useContext(StudyContext);
  const problem = lab?.problem ?? study?.session.problem;
  const [reading, setReading] = useState<Awaited<ReturnType<typeof readLine>>>();
  const [draft, setDraft] = useState<string | null>(null);
  const [message, setMessage] = useState("");
  const [alternative, setAlternative] = useState<typeof reading>();
  const [comparing, setComparing] = useState(false);
  const [comparisonError, setComparisonError] = useState("");
  const [checked, setChecked] = useState<string>();
  const [checking, setChecking] = useState(false);
  const lifetime = useRef<AbortSignal | null>(null);
  useEffect(() => {
    const controller = new AbortController();
    lifetime.current = controller.signal;
    void readLine(line, controller.signal, problem)
      .then((value) => {
        if (!controller.signal.aborted) setReading(value);
      })
      .catch((error) => {
        if (controller.signal.aborted) return;
        console.error("Could not read ink", error);
        setMessage("Couldn’t read this line. Tap Check to retry or enter LaTeX.");
        setDraft("");
      });
    return () => controller.abort();
  }, [line, problem]);

  const latex = draft ?? reading?.latex ?? "";
  const compare = async () => {
    const signal = lifetime.current;
    if (!signal || signal.aborted) return;
    setComparing(true);
    setComparisonError("");
    try {
      const candidate = await readLine(line, signal, problem, true);
      if (!signal.aborted) setAlternative(candidate);
    } catch {
      if (!signal.aborted)
        setComparisonError("Second reader unavailable. You can still edit the formula.");
    } finally {
      setComparing(false);
    }
  };
  const flags = new Set(latex === alternative?.latex ? alternative.flags : reading?.flags);
  const warnings = [
    flags.has("prime_risk") ? "A prime may be missing or misread. Check the function label." : "",
    flags.has("radical_risk") ? "Is that a v or a square root? Check what it covers." : "",
    flags.has("grouping_risk") ? "Check which terms belong under the radical or fraction bar." : "",
  ].filter(Boolean);
  const confirm = async () => {
    const signal = lifetime.current;
    if (!signal || signal.aborted) return;
    setChecking(true);
    setMessage("");
    try {
      if (lab) {
        const reply = await lab.submit(latex);
        if (!signal.aborted) {
          setChecked(latex);
          setMessage((reply.correct ? "Correct" : "Incorrect") + " · " + reply.message);
          onMark({ line, verdict: reply.correct ? "correct" : "incorrect" });
        }
        return;
      }
      const step = study ? await study.submit(latex) : await checkConfirmed(latex, signal);
      if (!signal.aborted) {
        setChecked(latex);
        setMessage(describeStep(step));
        onMark({ line, verdict: step.verdict });
      }
    } catch (error) {
      if (!signal.aborted) {
        console.error("Could not check step", error);
        setMessage(
          lab && error instanceof Error
            ? error.message
            : "Check failed. Your reading is still here. Try again.",
        );
      }
    } finally {
      setChecking(false);
    }
  };
  if (!reading && draft === null) return <span role="status">Reading…</span>;
  return (
    <>
      <div className={styles.preview}>
        <Formula tex={latex} />
      </div>
      {draft === null && reading && (
        <>
          <span>
            {reading.confidence === null
              ? "Confidence unavailable"
              : (100 * reading.confidence).toFixed(1) + "% token confidence"}
          </span>
          <button
            disabled={checking}
            onClick={() => {
              setDraft(latex);
              setMessage("");
            }}
          >
            Fix reading
          </button>
        </>
      )}
      <button
        className={styles.confirm}
        onClick={confirm}
        disabled={checking || checked === latex || !latex.trim() || latex.length > 500}
      >
        {checking ? "Checking…" : checked === latex ? "Checked" : "Confirm & check"}
      </button>
      {draft !== null && (
        <input
          aria-label="Edit LaTeX"
          placeholder="Enter LaTeX"
          autoFocus
          disabled={checking}
          value={draft}
          onChange={(e) => {
            setDraft(e.target.value);
            setMessage("");
          }}
        />
      )}
      {latex.length > 500 && <div role="alert">Shorten this step to 500 characters.</div>}
      {!alternative && !checked && (
        <button disabled={checking || comparing} onClick={compare}>
          {comparing ? "Reading again…" : "Second reading"}
        </button>
      )}
      {alternative && !checked && (
        <div className={styles.alternative}>
          <span>Second reading · {alternative.host}</span>
          <Formula tex={alternative.latex} />
          {latex === alternative.latex ? (
            <span>Same reading</span>
          ) : (
            <button
              disabled={checking}
              onClick={() => {
                setDraft(alternative.latex);
                setMessage("");
              }}
            >
              Use second reading
            </button>
          )}
          {draft !== null && reading && (
            <button
              disabled={checking}
              onClick={() => {
                setDraft(null);
                setMessage("");
              }}
            >
              Restore original
            </button>
          )}
        </div>
      )}
      {comparisonError && <div role="alert">{comparisonError}</div>}
      {warnings.length > 0 && !message && <div role="alert">{warnings.join(" ")}</div>}
      {message && <div role="status">{message}</div>}
    </>
  );
}
