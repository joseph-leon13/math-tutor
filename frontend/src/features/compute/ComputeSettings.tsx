import { useCallback, useEffect, useRef, useState } from "react";
import { ChevronDownIcon, ChevronLeftIcon, ChevronUpIcon } from "../icons/Icons.tsx";
import { requestBackends, ROLES, type BackendList, type Change } from "./backends.ts";
import { getCadence, saveCadence, type Cadence } from "./preferences.ts";
import styles from "./ComputeSettings.module.css";

const useBackends = () => {
  const [snapshot, setSnapshot] = useState<BackendList | null>(null);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const current = useRef<AbortController | null>(null);

  const refresh = useCallback(async (change?: Change) => {
    // A mutation supersedes an older poll. No poll can overtake a write.
    if (!change && current.current) return;
    current.current?.abort();
    const controller = new AbortController();
    current.current = controller;
    setSaving(Boolean(change));
    try {
      const next = await requestBackends(
        AbortSignal.any([controller.signal, AbortSignal.timeout(10000)]),
        change,
      );
      if (!controller.signal.aborted) {
        setSnapshot(next);
        setError("");
      }
    } catch (cause) {
      if (!controller.signal.aborted) {
        const reason = cause instanceof Error ? cause.message : "Connection failed.";
        setError(
          (change ? "Could not confirm the change. " : "Could not refresh status. ") + reason,
        );
      }
    } finally {
      if (!controller.signal.aborted) {
        current.current = null;
        setSaving(false);
      }
    }
  }, []);
  useEffect(() => {
    const first = window.setTimeout(() => void refresh(), 0);
    const timer = window.setInterval(() => void refresh(), 5000);
    return () => {
      window.clearTimeout(first);
      window.clearInterval(timer);
      current.current?.abort();
      current.current = null;
    };
  }, [refresh]);
  return { snapshot, saving, error, refresh };
};

const CadenceSettings = () => {
  const [cadence, setCadence] = useState(getCadence);
  const [failed, setFailed] = useState(false);
  const choose = (value: Cadence) => {
    try {
      saveCadence(value);
      setCadence(value);
      setFailed(false);
    } catch (error) {
      console.warn("[compute] Could not save ink cadence", error);
      setFailed(true);
    }
  };
  return (
    <section className={styles.card}>
      <h2>When to read ink</h2>
      <div className={styles.segment} role="group" aria-label="Ink reading cadence">
        <button aria-pressed={cadence === "auto"} onClick={() => choose("auto")}>
          Match the machine
        </button>
        <button aria-pressed={cadence === "manual"} onClick={() => choose("manual")}>
          Only on Check
        </button>
      </div>
      {failed && <p role="alert">Couldn’t save your choice on this device.</p>}
      <p>
        {cadence === "auto"
          ? "Read on every pen lift with Spark. On the desktop, tap Check my work to read ink."
          : "Tap Check my work to read ink on either machine."}
      </p>
      <div className={styles.row}>
        <strong>Verify math with SymPy</strong>
        <span className={styles.good}>Always on</span>
      </div>
      <p>Confirm each reading before checking your math.</p>
    </section>
  );
};

export const ComputeSettings = ({ onClose }: { onClose: () => void }) => {
  const dialog = useRef<HTMLDialogElement>(null);
  const { snapshot, saving, error, refresh } = useBackends();
  useEffect(() => {
    const element = dialog.current!;
    element.showModal();
    return () => element.close();
  }, []);
  return (
    <dialog
      ref={dialog}
      className={styles.dialog}
      aria-labelledby="compute-title"
      onCancel={onClose}
      onKeyDown={(event) => event.stopPropagation()}
    >
      <header className={styles.header}>
        <button onClick={onClose}>
          <ChevronLeftIcon />
          Back
        </button>
        <span>Settings</span> / Compute
      </header>
      <div className={styles.layout}>
        <section className={styles.stack}>
          <div>
            <h1 id="compute-title">Compute</h1>
            <p>Use the arrows to set machine priority. Your settings are saved locally.</p>
          </div>
          {error && <div role="alert">{error} Retrying automatically.</div>}
          {!snapshot && !error && <p role="status">Getting machine status…</p>}
          {snapshot?.backends.length === 0 && <p>No machines configured.</p>}
          {snapshot?.backends.map((backend, index) => {
            const selected = ROLES.some((role) => snapshot.active_roles[role] === backend.id);
            const patch = (patch: Change["patch"]) => void refresh({ id: backend.id, patch });
            const configured = ROLES.some((role) => backend.endpoints[role].base_url);
            return (
              <article
                key={backend.id}
                className={styles.card}
                data-active={selected}
                aria-label={backend.label}
              >
                <div className={styles.row}>
                  <span className={styles.rank}>{index + 1}</span>
                  <h3>{backend.label}</h3>
                  <div className={styles.arrows}>
                    <button
                      disabled={saving || index === 0}
                      aria-label={"Move " + backend.label + " up"}
                      onClick={() => patch({ order: index - 1 })}
                    >
                      <ChevronUpIcon />
                    </button>
                    <button
                      disabled={saving || index === snapshot.backends.length - 1}
                      aria-label={"Move " + backend.label + " down"}
                      onClick={() => patch({ order: index + 1 })}
                    >
                      <ChevronDownIcon />
                    </button>
                  </div>
                </div>
                <div className={styles.roles}>
                  {ROLES.map((role) => {
                    const health = backend.roles[role];
                    const endpoint = backend.endpoints[role];
                    const active = snapshot.active_roles[role] === backend.id;
                    const online = backend.enabled && health.status === "online";
                    const status = backend.away_for_repair
                      ? "Away for repair"
                      : !backend.enabled
                        ? "Disabled"
                        : !endpoint.base_url
                          ? "Unconfigured"
                          : active
                            ? "In use"
                            : health.status;
                    return (
                      <div key={role}>
                        <span className={styles.label}>
                          {role === "ocr" ? "Ink reader" : "Tutor model"}
                        </span>
                        <strong>{endpoint.model}</strong>
                        <span className={styles.address}>{endpoint.base_url}</span>
                        <span className={online ? styles.good : styles.status}>
                          {status.charAt(0).toUpperCase() + status.slice(1)}
                          {online &&
                            health.latency_ms !== null &&
                            " · " + Math.round(health.latency_ms) + " ms"}
                        </span>
                        {backend.enabled && !backend.away_for_repair && health.detail && (
                          <p>{health.detail}</p>
                        )}
                      </div>
                    );
                  })}
                </div>
                <div className={styles.actions}>
                  <button
                    disabled={saving || !configured}
                    onClick={() => patch({ away_for_repair: !backend.away_for_repair })}
                  >
                    {backend.away_for_repair ? "Mark as back" : "Away for repair"}
                  </button>
                  <label>
                    <input
                      type="checkbox"
                      role="switch"
                      checked={backend.enabled}
                      disabled={saving || !configured}
                      onChange={(event) => patch({ enabled: event.target.checked })}
                    />
                    Enabled
                  </label>
                </div>
              </article>
            );
          })}
        </section>
        <aside className={styles.stack}>
          <section className={styles.card}>
            <h2>Fallback</h2>
            <div className={styles.row}>
              <strong>Switch automatically</strong>
              <span className={styles.good}>On</span>
            </div>
            <p>
              The tutor and ink reader switch independently to the next available machine. Disabled
              machines and machines away for repair are skipped.
            </p>
            <button disabled={saving} onClick={() => void refresh()}>
              Refresh status
            </button>
          </section>
          <CadenceSettings />
          <div className={styles.local}>
            <strong>Local only.</strong> Your ink and questions stay on your network.
          </div>
        </aside>
      </div>
    </dialog>
  );
};
