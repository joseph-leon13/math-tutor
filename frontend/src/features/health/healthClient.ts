// Typed client for GET /api/v1/health with runtime shape validation. Never throws: an
// unreachable API or an unexpected payload becomes a state the UI can show.

export type BackendStatus = "online" | "offline" | "away" | "unknown";

export interface BackendInfo {
  id: string;
  label: string;
  status: BackendStatus;
  latencyMs: number | null;
}

export interface HealthSnapshot {
  status: string;
  ocrHost: string | null;
  active: { id: string; label: string; latencyMs: number | null } | null;
  backends: BackendInfo[];
}

export type HealthResult =
  { kind: "ok"; snapshot: HealthSnapshot } | { kind: "unreachable" } | { kind: "invalidShape" };

const BACKEND_STATUSES: readonly string[] = ["online", "offline", "away", "unknown"];

const isRecord = (value: unknown): value is Record<string, unknown> =>
  typeof value === "object" && value !== null && !Array.isArray(value);

const parseLatency = (value: unknown): number | null =>
  typeof value === "number" && Number.isFinite(value) && value >= 0 ? value : null;

const parseBackend = (value: unknown): BackendInfo | null => {
  if (!isRecord(value)) return null;
  const { id, label, status, latency_ms: latency } = value;
  if (typeof id !== "string" || typeof label !== "string") return null;
  if (typeof status !== "string" || !BACKEND_STATUSES.includes(status)) return null;

  return { id, label, status: status as BackendStatus, latencyMs: parseLatency(latency) };
};

/** Returns null when the payload does not match the documented contract. */
export const parseHealthPayload = (payload: unknown): HealthSnapshot | null => {
  if (!isRecord(payload) || typeof payload.status !== "string") return null;
  const router = payload.router;
  if (!isRecord(router) || !Array.isArray(router.backends)) return null;

  const backends: BackendInfo[] = [];
  for (const entry of router.backends) {
    const backend = parseBackend(entry);
    if (!backend) return null;
    backends.push(backend);
  }

  let active: HealthSnapshot["active"] = null;
  if (router.active !== null && router.active !== undefined) {
    if (!isRecord(router.active)) return null;
    const { id, label, latency_ms: latency } = router.active;
    if (typeof id !== "string" || typeof label !== "string") return null;
    active = { id, label, latencyMs: parseLatency(latency) };
  }

  const roles = router.active_roles;
  const ocrHost = isRecord(roles) && typeof roles.ocr === "string" ? roles.ocr : null;
  return { status: payload.status, active, backends, ocrHost };
};

export const fetchHealth = async (signal: AbortSignal): Promise<HealthResult> => {
  let response: Response;
  try {
    response = await fetch("/api/v1/health", { signal, headers: { Accept: "application/json" } });
  } catch {
    return { kind: "unreachable" };
  }
  if (!response.ok) return { kind: "unreachable" };

  let payload: unknown;
  try {
    payload = await response.json();
  } catch {
    return { kind: "invalidShape" };
  }
  const snapshot = parseHealthPayload(payload);

  return snapshot ? { kind: "ok", snapshot } : { kind: "invalidShape" };
};
