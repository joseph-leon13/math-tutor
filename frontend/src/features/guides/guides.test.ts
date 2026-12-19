import { linkedGuide } from "./links";
import { it, expect } from "vitest";
import katex from "katex";
import { library, lookup, entries } from "./library";
import { trace, initial, confusion, sigmoid } from "./simulations";
it("includes one practice link per catalog skill and unique reader destinations", () => {
  const chapters = library.flatMap((g) => g.chapters);
  const skills = chapters.flatMap((c) => (c.skill ? [c.skill] : []));
  expect(new Set(skills).size).toBe(94);
  expect(skills.length).toBe(94);
  expect(new Set(library.map((g) => g.subject)).size).toBe(library.length);
  expect(entries.length).toBeGreaterThan(chapters.length);
});
for (const guide of library)
  it("renders all steps in " + guide.subject, () => {
    expect(new Set(guide.chapters.map((c) => c.title)).size).toBe(guide.chapters.length);
    for (const c of guide.chapters) {
      expect(c.terms.length).toBeGreaterThan(0);
      expect(c.steps.length).toBeGreaterThan(0);
      for (const [tex] of c.steps)
        katex.renderToString(tex, { throwOnError: true, strict: "error", trust: false });
    }
  });
it("looks up jargon and notation across subjects", () => {
  expect(lookup("  bias ")[0]!.term.toLowerCase()).toContain("bias");
  expect(lookup("∂").some((e) => e.term.includes("∂"))).toBe(true);
  expect(lookup("missing-sample-term")).toHaveLength(0);
});
it("matches finite differences for both weights and both biases before applying simultaneous updates", () => {
  for (const params of [initial, { w1: -0.6, w2: -0.4, b1: 0.2, b2: -0.1 }]) {
    const run = trace(params, 0.5);
    for (const name of Object.keys(params) as (keyof typeof params)[]) {
      const loss = (step: number) => trace({ ...params, [name]: params[name] + step }, 0).loss;
      const slope = (loss(0.00001) - loss(-0.00001)) / 0.00002;
      expect(run.next[name]).toBeCloseTo(params[name] - 0.5 * slope, 9);
    }
    expect(trace(run.next, 0.5).loss).toBeLessThan(run.loss);
  }
  expect(trace(trace(initial, 0.5).next, 0.5).p).toBeCloseTo(0.63711618, 7);
});
it("checks midpoints and includes predictions equal to the threshold", () => {
  expect(sigmoid(0)).toBe(0.5);
  expect(confusion(0.5)).toMatchObject({ tp: 3, tn: 3, fp: 1, fn: 1 });
  expect(confusion(0.8)).toMatchObject({ tp: 1, tn: 3, fp: 1, fn: 3 });
});

it("opens both tutorial links and leaves existing notebook links alone", () => {
  const open = (suffix: string) => linkedGuide(new URL("http://localhost/?guide=" + suffix));
  expect(open("ml")).toBe("Data science & machine learning");
  expect(open("neural")).toBe("Neural networks");
  expect(open("ml#scratch")).toBeUndefined();
  expect(open("neural#session-123")).toBeUndefined();
  expect(open("unknown")).toBeUndefined();
});
