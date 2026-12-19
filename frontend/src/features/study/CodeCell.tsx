import { useEffect, useRef, useState } from "react";
import { failure, type Cell } from "./api.ts";
import styles from "./Study.module.css";

export function CodeCell({
  cell,
  onRun,
  storageKey,
  onEdit,
}: {
  cell: Cell;
  onRun: (passed: boolean, answer: string) => Promise<void>;
  storageKey: string;
  onEdit?: () => void;
}) {
  const [source, setSource] = useState(() => localStorage.getItem(storageKey) ?? cell.starter);
  const [running, setRunning] = useState(false);
  const [output, setOutput] = useState("");
  const active = useRef<Worker | null>(null);
  const timer = useRef<number>(0);
  useEffect(
    () => () => {
      active.current?.terminate();
      window.clearTimeout(timer.current);
    },
    [],
  );
  const stop = () => {
    active.current?.terminate();
    window.clearTimeout(timer.current);
    setRunning(false);
  };
  function run() {
    const worker = new Worker("/experiment.js", { type: "module" });
    active.current = worker;
    setRunning(true);
    setOutput("Starting local Python + NumPy…");
    timer.current = window.setTimeout(() => {
      stop();
      setOutput("Stopped after 30 seconds. Check the loop bounds.");
    }, 30000);
    worker.onerror = (event) => {
      stop();
      setOutput(event.message || "Local Python runtime unavailable.");
    };
    worker.onmessage = async ({ data: report }) => {
      if (typeof report.output !== "string") return;
      worker.terminate();
      window.clearTimeout(timer.current);
      setOutput(report.output);
      try {
        if (typeof report.passed === "boolean") await onRun(report.passed, source);
      } catch (error) {
        setOutput(report.output + "\nCould not save this attempt. " + failure(error));
      } finally {
        stop();
      }
    };
    worker.postMessage({ source, tests: cell.tests });
  }
  return (
    <div className={styles.stack}>
      <label>
        Python · NumPy
        <textarea
          aria-label="Python code"
          className={styles.code}
          spellCheck={false}
          disabled={running}
          maxLength={16000}
          rows={13}
          value={source}
          onChange={(e) => {
            onEdit?.();
            setSource(e.target.value);
            localStorage.setItem(storageKey, e.target.value);
            setOutput("");
          }}
        />
      </label>
      <button
        className={styles.primary}
        disabled={!source.trim()}
        onClick={
          running
            ? () => {
                stop();
                setOutput("Stopped.");
              }
            : run
        }
      >
        {running ? "Stop" : "Run experiment"}
      </button>
      {output && <pre role="status">{output}</pre>}
    </div>
  );
}
