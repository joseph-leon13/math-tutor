import { useState } from "react";
import { api, failure } from "./api.ts";
import { CodeCell } from "./CodeCell.tsx";
import styles from "./Study.module.css";

const milestone = {
  starter: `import numpy as np

# Implement gradient descent on 0.5 ||Ax-b||².
# Return the iterate after exactly "steps" updates.
def fit(A, b, rate, steps):
    x = np.zeros(A.shape[1])
    for _ in range(steps):
        # Compute the gradient and update x.
        pass
    return x

A = np.diag([1., 3.])
b = np.array([2., 3.])
for rate in [0.1, 0.3]:
    print(rate, fit(A, b, rate, 50))`,
  tests: `A = np.diag([1., 3.])
b = np.array([2., 3.])
np.testing.assert_allclose(fit(A,b,0.1,1), [0.2,0.9])
np.testing.assert_allclose(fit(A,b,0.1,150), [2.,1.], atol=1e-5)
assert np.linalg.norm(fit(A,b,0.3,50)) > 10
np.testing.assert_allclose(fit(np.eye(3),np.ones(3),0.5,2),np.full(3,0.75))`,
};

export function Seminar() {
  const current = new Date().toISOString().slice(0, 7);
  const [month, setMonth] = useState(current);
  const months = Array.from(
    new Set([
      current,
      ...Object.keys(localStorage).flatMap(
        (key) => key.match(/^seminar-(\d{4}-\d{2})(?:-|$)/)?.[1] ?? [],
      ),
    ]),
  )
    .sort()
    .reverse();
  return (
    <div className={styles.stack}>
      <label className={styles.row}>
        Seminar notebook
        <select value={month} onChange={(e) => setMonth(e.target.value)}>
          {months.map((m) => (
            <option key={m}>{m}</option>
          ))}
        </select>
      </label>
      <Paper key={month} month={month} />
    </div>
  );
}
function Paper({ month }: { month: string }) {
  const key = "seminar-" + month;
  const [paper, setPaper] = useState<string[]>(() =>
    JSON.parse(localStorage.getItem(key) ?? '["","","","","",""]'),
  );
  const [editing, setEditing] = useState(!paper[1]);
  const [advice, setAdvice] = useState("");
  const [busy, setBusy] = useState(false);
  async function discuss() {
    setBusy(true);
    try {
      const reply = await api<{ message: string }>("seminar/discussions", {
        source: paper[1],
        reconstruction: paper[2],
        assumptions: paper[3],
        failure_case: paper[4],
      });
      setAdvice(reply.message);
    } catch (error) {
      setAdvice(failure(error));
    } finally {
      setBusy(false);
    }
  }
  const [custom, setCustom] = useState(() => localStorage.getItem(key + "-custom") === "yes");
  const [tests, setTests] = useState(() => localStorage.getItem(key + "-tests") ?? "");
  const [revealed, setRevealed] = useState(false);
  const [passed, setPassed] = useState(() => localStorage.getItem(key + "-passed") === "yes");
  function clearPass() {
    setPassed(false);
    localStorage.removeItem(key + "-passed");
  }
  function update(index: number, value: string) {
    setAdvice("");
    const next = [...paper];
    next[index] = value;
    setPaper(next);
    localStorage.setItem(key, JSON.stringify(next));
  }
  const field = (label: string, index: number) => (
    <label key={index}>
      {label}
      <textarea
        disabled={busy}
        maxLength={index === 1 ? 10000 : 3000}
        rows={4}
        value={paper[index]}
        onChange={(e) => update(index, e.target.value)}
      />
    </label>
  );
  return (
    <div className={styles.columns}>
      <section className={styles.card}>
        <h2>Paper deconstruction</h2>
        <p>
          Paste an abstract or arXiv excerpt. Put the result and proof in the second field, then
          close the source. Notes stay on this device.
        </p>
        {editing ? (
          <>
            {field("Title and motivation", 0)}
            {field("Theorem, result and proof", 1)}
            <button
              disabled={!paper[0]?.trim() || !paper[1]?.trim()}
              onClick={() => {
                setEditing(false);
                setRevealed(false);
              }}
            >
              Hide the proof and begin
            </button>
          </>
        ) : (
          <>
            <button onClick={() => setEditing(true)}>Edit source material</button>
            <p>{paper[0]}</p>
            {field("Reconstruct the theorem", 2)}
            {field("List necessary assumptions", 3)}
            {field("Give a failure case", 4)}
            <button
              disabled={!paper.slice(0, 5).every((v) => v.trim())}
              onClick={() => setRevealed(!revealed)}
            >
              {revealed ? "Hide result" : "Compare with the paper"}
            </button>
            {revealed && (
              <>
                <pre>{paper[1]}</pre>
                {field("What would you change in your argument?", 5)}
                <button disabled={busy} onClick={discuss}>
                  Ask the local tutor for a challenge
                </button>
                <p role="status">{busy ? "Reading the excerpt…" : advice}</p>
              </>
            )}
          </>
        )}
      </section>
      <section className={styles.card}>
        <small>
          {month} · Reproduction {passed ? "✓" : ""}
        </small>
        <label className={styles.point}>
          <input
            type="checkbox"
            checked={custom}
            onChange={(e) => {
              setCustom(e.target.checked);
              localStorage.setItem(key + "-custom", e.target.checked ? "yes" : "no");
              clearPass();
            }}
          />
          Reproduce my own paper
        </label>
        {custom ? (
          <>
            <h2>Test a prediction from the paper</h2>
            <p>
              Choose a small example and write an assertion for the expected behavior. Run only code
              you trust. These checks are for self-assessment.
            </p>
            <label>
              Python assertions
              <textarea
                rows={5}
                maxLength={4000}
                value={tests}
                onChange={(e) => {
                  setTests(e.target.value);
                  localStorage.setItem(key + "-tests", e.target.value);
                  clearPass();
                }}
                placeholder="assert np.isclose(estimate, expected)"
              />
            </label>
          </>
        ) : (
          <>
            <h2>When does descent diverge?</h2>
            <p>
              Reproduce the stability boundary for a quadratic loss. Compare rates 0.1 and 0.3 with
              the bound 2 / λmax(AᵀA). Explain the difference in your notes.
            </p>
          </>
        )}
        <CodeCell
          key={custom ? tests : "standard"}
          onEdit={clearPass}
          storageKey={key + (custom ? "-paper-code" : "-code")}
          cell={
            custom
              ? {
                  starter: "import numpy as np\n\n# Implement the paper’s algorithm here.\n",
                  tests: /^\s*assert\b/m.test(tests)
                    ? tests
                    : 'raise AssertionError("Add an assertion for your prediction.")',
                }
              : milestone
          }
          onRun={async (ok) => {
            if (ok) {
              localStorage.setItem(key + "-passed", "yes");
              setPassed(true);
            } else clearPass();
          }}
        />
      </section>
    </div>
  );
}
