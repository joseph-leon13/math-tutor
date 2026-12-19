import { afterEach, expect, it, vi } from "vitest";
import { createPaintScheduler } from "./paintScheduler.ts";

afterEach(() => vi.unstubAllGlobals());

it("repaints after StrictMode cleanup and coalesces overlapping requests", () => {
  const frames = new Map<number, FrameRequestCallback>();
  let id = 0;
  vi.stubGlobal("requestAnimationFrame", (callback: FrameRequestCallback) => {
    const handle = id++;
    frames.set(handle, callback);
    return handle;
  });
  vi.stubGlobal("cancelAnimationFrame", (handle: number) => frames.delete(handle));
  const paint = vi.fn();
  const scheduler = createPaintScheduler();
  scheduler.request(paint);
  scheduler.cancel();
  expect(frames.size).toBe(0);
  scheduler.request(paint);
  scheduler.request(paint);
  expect(frames.size).toBe(1);
  for (const callback of frames.values()) callback(0);
  frames.clear();
  expect(paint).toHaveBeenCalledOnce();
  scheduler.request(paint);
  expect(frames.size).toBe(1);
});
