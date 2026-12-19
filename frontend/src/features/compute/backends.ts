import type { BackendStatus } from "../health/healthClient.ts";

export const ROLES = ["tutor", "ocr"] as const;
type Role = (typeof ROLES)[number];

interface Backend {
  id: string;
  label: string;
  enabled: boolean;
  away_for_repair: boolean;
  endpoints: Record<Role, { model: string; base_url: string | null }>;
  roles: Record<Role, { status: BackendStatus; latency_ms: number | null; detail: string | null }>;
}

export interface BackendList {
  backends: Backend[];
  active_roles: Record<Role, string | null>;
}

export type Change = {
  id: string;
  patch: { enabled: boolean } | { away_for_repair: boolean } | { order: number };
};

const record = (value: unknown): value is Record<string, unknown> =>
  typeof value === "object" && value !== null && !Array.isArray(value);
const nullableText = (value: unknown) => value === null || typeof value === "string";

const isBackend = (value: unknown): value is Backend => {
  if (!record(value)) return false;
  const { id, label, enabled, away_for_repair, roles, endpoints } = value;
  return (
    typeof id === "string" &&
    typeof label === "string" &&
    typeof enabled === "boolean" &&
    typeof away_for_repair === "boolean" &&
    record(roles) &&
    record(endpoints) &&
    ROLES.every((role) => {
      const health = roles[role];
      const model = endpoints[role];
      return (
        record(health) &&
        record(model) &&
        typeof model.model === "string" &&
        nullableText(model.base_url) &&
        nullableText(health.detail) &&
        typeof health.status === "string" &&
        ["online", "offline", "away", "unknown"].includes(health.status) &&
        (health.latency_ms === null ||
          (typeof health.latency_ms === "number" && health.latency_ms >= 0))
      );
    })
  );
};

const isBackendList = (value: unknown): value is BackendList => {
  if (!record(value)) return false;
  const { backends, active_roles } = value;
  return (
    Array.isArray(backends) &&
    backends.every(isBackend) &&
    record(active_roles) &&
    ROLES.every(
      (role) =>
        nullableText(active_roles[role]) &&
        (active_roles[role] === null ||
          backends.some((backend) => backend.id === active_roles[role])),
    )
  );
};

export const requestBackends = async (
  signal: AbortSignal,
  change?: Change,
): Promise<BackendList> => {
  const path = "/api/v1/backends";
  const response = await fetch(change ? path + "/" + encodeURIComponent(change.id) : path, {
    signal,
    ...(change
      ? {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(change.patch),
        }
      : {}),
  });
  const payload: unknown = await response.json();
  if (!response.ok) {
    if (record(payload) && record(payload.error) && typeof payload.error.message === "string")
      throw new Error(payload.error.message);
    throw new Error("Compute request failed (" + response.status + ").");
  }
  if (!isBackendList(payload)) throw new Error("Unexpected compute response.");
  return payload;
};
