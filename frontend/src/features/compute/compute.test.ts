import { afterEach, expect, it, vi } from "vitest";
import { getCadence, saveCadence } from "./preferences.ts";
import { requestBackends } from "./backends.ts";

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

it("stores manual cadence locally and defaults to matching the machine", () => {
  const store = new Map();
  vi.stubGlobal("localStorage", { getItem: store.get.bind(store), setItem: store.set.bind(store) });
  expect(getCadence()).toBe("auto");
  saveCadence("manual");
  expect(getCadence()).toBe("manual");
  saveCadence("auto");
  expect(getCadence()).toBe("auto");
});

const signal = new AbortController().signal;
const model = { model: "example", base_url: null };
const health = { status: "online", latency_ms: 12, detail: null };
const machine = {
  id: "a/b",
  label: "A",
  enabled: true,
  away_for_repair: false,
  roles: { tutor: health, ocr: health },
  endpoints: { tutor: model, ocr: model },
};
const snapshot = { backends: [machine], active_roles: { tutor: null, ocr: "a/b" } };
it("sends only the requested priority change and reads the role split", async () => {
  const fetch = vi.fn().mockResolvedValue(Response.json(snapshot));
  vi.stubGlobal("fetch", fetch);
  expect(await requestBackends(signal, { id: machine.id, patch: { order: 0 } })).toEqual(snapshot);
  expect(fetch).toHaveBeenCalledWith(
    "/api/v1/backends/a%2Fb",
    expect.objectContaining({ method: "PATCH", body: '{"order":0}' }),
  );
});
it("rejects partial role state", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn()
      .mockResolvedValue(
        Response.json({ ...snapshot, backends: [{ ...machine, roles: { tutor: health } }] }),
      ),
  );
  await expect(requestBackends(signal)).rejects.toThrow("Unexpected compute response");
});
it("surfaces server rejections", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn()
      .mockResolvedValue(Response.json({ error: { message: "Unconfigured" } }, { status: 422 })),
  );
  await expect(
    requestBackends(signal, { id: machine.id, patch: { enabled: true } }),
  ).rejects.toThrow("Unconfigured");
});
