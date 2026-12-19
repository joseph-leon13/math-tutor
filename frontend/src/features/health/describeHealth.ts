// Pure mapping from a health result to the compute pill's text and tone.
import type { HealthResult } from "./healthClient.ts";

export type PillTone = "ok" | "degraded" | "down" | "pending";

export interface PillView {
  /** Bold lead text, e.g. "Spark". */
  label: string;
  /** Muted trailing text, e.g. " · 42 ms". */
  detail: string;
  tone: PillTone;
}

export const describeHealth = (result: HealthResult | null): PillView => {
  if (result === null) return { label: "Checking…", detail: "", tone: "pending" };
  if (result.kind === "unreachable") return { label: "Offline", detail: "", tone: "down" };
  if (result.kind === "invalidShape") return { label: "No backend", detail: "", tone: "down" };

  const { active, backends } = result.snapshot;
  if (!active) return { label: "No backend", detail: "", tone: "down" };

  if (result.snapshot.ocrHost && result.snapshot.ocrHost !== active.id)
    return {
      label: active.label,
      detail: " · OCR on " + result.snapshot.ocrHost,
      tone: "degraded",
    };
  const unavailable = backends.filter(
    (backend) => backend.id !== active.id && backend.status !== "online",
  );
  if (unavailable.length > 0) {
    const names = unavailable.map((backend) => `${backend.label} ${backend.status}`).join(", ");

    return { label: active.label, detail: ` · ${names}`, tone: "degraded" };
  }

  const latency = active.latencyMs === null ? "" : ` · ${Math.round(active.latencyMs)} ms`;

  return { label: active.label, detail: latency, tone: "ok" };
};
