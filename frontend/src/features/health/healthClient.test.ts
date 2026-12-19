import { afterEach, describe, expect, it, vi } from "vitest";

import { describeHealth } from "./describeHealth.ts";
import { fetchHealth, parseHealthPayload } from "./healthClient.ts";

const validPayload = {
  status: "ok",
  router: {
    active: { id: "spark", label: "Spark", latency_ms: 42 },
    backends: [
      { id: "spark", label: "Spark", status: "online", latency_ms: 42 },
      { id: "desktop", label: "Desktop 5070", status: "online", latency_ms: 90 },
    ],
  },
};

describe("parseHealthPayload", () => {
  it("accepts the documented shape", () => {
    const snapshot = parseHealthPayload(validPayload);
    expect(snapshot?.active).toEqual({ id: "spark", label: "Spark", latencyMs: 42 });
    expect(snapshot?.backends).toHaveLength(2);
  });

  it("accepts a null active backend", () => {
    const snapshot = parseHealthPayload({
      status: "degraded",
      router: { active: null, backends: [] },
    });
    expect(snapshot?.active).toBeNull();
  });

  it.each([
    ["null", null],
    ["a string", "ok"],
    ["missing router", { status: "ok" }],
    ["backends not an array", { status: "ok", router: { active: null, backends: {} } }],
    [
      "unknown backend status",
      {
        status: "ok",
        router: { active: null, backends: [{ id: "a", label: "A", status: "melting" }] },
      },
    ],
    ["bad active", { status: "ok", router: { active: { id: 3 }, backends: [] } }],
  ])("rejects %s", (_name, payload) => {
    expect(parseHealthPayload(payload)).toBeNull();
  });
});

describe("fetchHealth", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("reports unreachable when fetch rejects", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("network down")));
    expect(await fetchHealth(new AbortController().signal)).toEqual({ kind: "unreachable" });
  });

  it("reports unreachable on a non-2xx response", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("nope", { status: 502 })));
    expect(await fetchHealth(new AbortController().signal)).toEqual({ kind: "unreachable" });
  });

  it("reports invalidShape for non-JSON or wrong-shape bodies", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response("<html>", { status: 200 })));
    expect(await fetchHealth(new AbortController().signal)).toEqual({ kind: "invalidShape" });

    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json({ hello: 1 })));
    expect(await fetchHealth(new AbortController().signal)).toEqual({ kind: "invalidShape" });
  });

  it("parses a valid response", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json(validPayload)));
    const result = await fetchHealth(new AbortController().signal);
    expect(result.kind).toBe("ok");
  });
});

describe("describeHealth", () => {
  const ok = (payload: unknown) => {
    const snapshot = parseHealthPayload(payload);
    if (!snapshot) throw new Error("fixture invalid");

    return { kind: "ok", snapshot } as const;
  };

  it("shows the active backend and latency", () => {
    expect(describeHealth(ok(validPayload))).toEqual({
      label: "Spark",
      detail: " · 42 ms",
      tone: "ok",
    });
  });

  it("shows fallback with the offline backend named", () => {
    const view = describeHealth(
      ok({
        status: "degraded",
        router: {
          active: { id: "desktop", label: "Desktop 5070", latency_ms: 90 },
          backends: [
            { id: "spark", label: "Spark", status: "offline", latency_ms: null },
            { id: "desktop", label: "Desktop 5070", status: "online", latency_ms: 90 },
          ],
        },
      }),
    );
    expect(view).toEqual({ label: "Desktop 5070", detail: " · Spark offline", tone: "degraded" });
  });

  it("falls back to Offline / No backend / Checking", () => {
    expect(describeHealth({ kind: "unreachable" }).label).toBe("Offline");
    expect(describeHealth({ kind: "invalidShape" }).label).toBe("No backend");
    expect(
      describeHealth(ok({ status: "down", router: { active: null, backends: [] } })).label,
    ).toBe("No backend");
    expect(describeHealth(null).label).toBe("Checking…");
  });
});

it("keeps desktop OCR cadence independent of the Spark tutor", () => {
  const snapshot = parseHealthPayload({
    ...validPayload,
    router: { ...validPayload.router, active_roles: { ocr: "desktop", tutor: "spark" } },
  });
  expect(snapshot?.ocrHost).toBe("desktop");
  if (snapshot) expect(describeHealth({ kind: "ok", snapshot }).detail).toContain("desktop");
});
