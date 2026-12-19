import { useState } from "react";
import { api, failure, type Question } from "./api.ts";
import styles from "./Study.module.css";

type Evidence = { point_id: number; covered: boolean; evidence: string };
export function Rubric({
  question,
  phase,
  id,
  save,
}: {
  question: Question;
  phase: string;
  id: string;
  save: (covered: boolean[], answer: string) => Promise<void>;
}) {
  const key = id + "-" + phase;
  const [answer, setAnswer] = useState(() => localStorage.getItem(key) ?? "");
  const [evidence, setEvidence] = useState<Evidence[]>();
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const review = async () => {
    setBusy(true);
    setMessage("");
    try {
      const coverage = await api<{ points: Evidence[] }>("rubric", {
        session_id: id,
        phase,
        answer,
      });
      setEvidence(coverage.points);
    } catch (error) {
      setMessage(failure(error) + ". Review each point yourself.");
      setEvidence(
        question.points.map((_, point_id) => ({ point_id, evidence: "", covered: false })),
      );
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className={styles.stack}>
      <label>
        {question.question}
        <textarea
          disabled={busy}
          maxLength={3000}
          rows={4}
          value={answer}
          onChange={(e) => {
            setAnswer(e.target.value);
            localStorage.setItem(key, e.target.value);
            setEvidence(undefined);
            setMessage("");
          }}
        />
      </label>
      {message && <span role="status">{message}</span>}
      {!evidence ? (
        <button onClick={review} disabled={!answer.trim() || busy}>
          {busy ? "Looking for evidence…" : "Review my argument"}
        </button>
      ) : (
        <>
          <strong>Confirm what your answer covers</strong>
          {evidence.map((item, i) => (
            <label key={i} className={styles.point}>
              <input
                type="checkbox"
                checked={item.covered}
                disabled={busy}
                onChange={() =>
                  setEvidence(evidence.map((p) => (p === item ? { ...p, covered: !p.covered } : p)))
                }
              />
              <span>
                {question.points[i]}
                {item.evidence && <blockquote>“{item.evidence}”</blockquote>}
              </span>
            </label>
          ))}
          <button
            disabled={busy}
            onClick={async () => {
              setBusy(true);
              try {
                await save(
                  evidence.map((p) => p.covered),
                  answer,
                );
                setMessage("Assessment saved.");
                setEvidence(undefined);
              } catch (error) {
                setMessage(failure(error));
              } finally {
                setBusy(false);
              }
            }}
          >
            Save assessment
          </button>
        </>
      )}
    </div>
  );
}
