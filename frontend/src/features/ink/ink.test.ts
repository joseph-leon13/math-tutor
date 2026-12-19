import { afterEach, describe, expect, it, vi } from "vitest";
import { checkConfirmed } from "./client.ts";
import { inkLines, changedLine } from "./lines.ts";
import type { Stroke } from "../notebook/model/types.ts";

const pen = (y: number, end = y): Stroke => ({
  id: String(y),
  tool: "pen",
  width: 3,
  color: "ink",
  points: [y, end].map((y) => ({ x: 0, y, t: 0, pressure: 0.5 })),
});
describe("line crops", () => {
  const a = pen(22, 51),
    b = pen(90, 130),
    prime = pen(10, 16);
  it("includes detached primes, ignores highlighting and returns to the edited line", () => {
    const lines = inkLines([b, a, { ...pen(0, 130), tool: "highlighter" }, prime]);
    expect(lines).toEqual([[prime, a], [b]]);
    expect(changedLine(lines, [a, b])).toBe(0);
    expect(changedLine(inkLines([a, b]), [a, b, prime])).toBe(0);
  });
  it("re-reads the original row when erasing a prime level with the row above", () => {
    const upper = pen(10, 36);
    const lower = pen(43, 74);
    const mark = pen(35, 41);
    upper.points.forEach((p) => (p.x = 200));
    expect(inkLines([upper, lower, mark])).toEqual([[upper], [mark, lower]]);
    expect(changedLine([[upper], [lower]], [upper, lower, mark])).toBe(1);
  });
  it("doesn't substitute another line for a fully erased one", () => {
    expect(changedLine([[b]], [a, b])).toBe(-1);
    expect(inkLines([])).toEqual([]);
  });
});
describe("confirmation", () => {
  afterEach(() => vi.unstubAllGlobals());
  it("passes the edited label to SymPy verbatim", async () => {
    const post = vi
      .fn()
      .mockResolvedValue(Response.json({ steps: [{ verdict: "incorrect", detail: "Mismatch" }] }));
    vi.stubGlobal("fetch", post);
    const step = "f'(x)=2x";
    expect(await checkConfirmed(step, new AbortController().signal)).toMatchObject({
      verdict: "incorrect",
      detail: "Mismatch",
    });
    expect(post.mock.calls[0]?.[0]).toBe("/api/v1/check");
    expect(JSON.parse(post.mock.calls[0]?.[1].body).steps_latex).toEqual([step]);
  });
  it("blocks empty steps and rejects unexpected grading replies", async () => {
    const post = vi.fn().mockResolvedValue(Response.json({ steps: [] }));
    vi.stubGlobal("fetch", post);
    const signal = new AbortController().signal;
    await expect(checkConfirmed(" ", signal)).rejects.toThrow();
    expect(post).not.toHaveBeenCalled();
    await expect(checkConfirmed("x", signal)).rejects.toThrow();
  });
});

import { lineKey } from "./annotations.ts";
it("retains a grade on restored ink and hides it if a prime moves or disappears", () => {
  const line = [pen(10, 30), pen(8, 12)];
  expect(lineKey(structuredClone(line))).toBe(lineKey(line));
  expect(lineKey(line.slice(0, 1))).not.toBe(lineKey(line));
  const shifted = structuredClone(line);
  shifted[1]!.points[0]!.x += 30;
  expect(lineKey(shifted)).not.toBe(lineKey(line));
});

import { readingGroups } from "./lines.ts";
it("can group a stacked fraction or matrix without highlighting", () => {
  const a = pen(20, 55),
    b = pen(90, 124),
    strokes = [a, b, { ...pen(0, 150), tool: "highlighter" as const }];
  expect(readingGroups(strokes, false)).toHaveLength(2);
  expect(readingGroups(strokes, true)).toEqual([[a, b]]);
  expect(readingGroups([], true)).toEqual([]);
});
