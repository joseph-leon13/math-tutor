import { useState } from "react";
import { exportInk, restoreInk } from "./backup.ts";
import { failure } from "../../study/api.ts";
import ui from "../../study/Study.module.css";

export function Backup() {
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  async function run(file?: File) {
    setBusy(true);
    try {
      if (file) {
        const count = await restoreInk(await file.text());
        setMessage("Restored " + count + " new pages. Existing pages and drafts were kept.");
      } else {
        const json = await exportInk();
        const link = document.createElement("a");
        link.href = URL.createObjectURL(new Blob([json], { type: "application/json" }));
        link.download = "notebook-ink-" + new Date().toISOString().slice(0, 10) + ".json";
        link.click();
        setTimeout(() => URL.revokeObjectURL(link.href), 60000);
        setMessage("Ink and notes exported. Back up study history separately.");
      }
    } catch (error) {
      setMessage(failure(error));
    } finally {
      setBusy(false);
    }
  }
  return (
    <details className={ui.card}>
      <summary>Back up or restore ink</summary>
      <p>
        Save pages, margin marks, drafts and seminar notes for this browser. Study history is stored
        separately in SQLite. Restore only your own files. New pages are appended and existing
        drafts stay in place. Rerun restored experiments to check them.
      </p>
      <div className={ui.row}>
        <button disabled={busy} onClick={() => run()}>
          Export ink and notes
        </button>
        <label>
          Restore from file{" "}
          <input
            disabled={busy}
            type="file"
            accept=".json"
            onChange={(e) => {
              const file = e.target.files?.[0];
              e.target.value = "";
              if (file) void run(file);
            }}
          />
        </label>
      </div>
      <p role="status">{busy ? "Working…" : message}</p>
    </details>
  );
}
