import { expect, it } from "vitest";
import { sampleSummary, fittedLine } from "./statistics.ts";
it("illustrates changes in mean and sample spread while holding the median fixed", () => {
  const start = sampleSummary(6);
  expect(start.mean).toBe(4);
  expect(start.variance).toBe(2.5);
  const end = sampleSummary(16);
  expect(end.mean).toBe(6);
  expect(end.median).toBe(start.median);
  expect(end.sd).toBeGreaterThan(start.sd);
});
it("recomputes the least squares fit including the changed point", () => {
  expect(fittedLine(10)).toMatchObject({ slope: 2, intercept: 2, r: 1, residual: 0 });
  const changed = fittedLine(5);
  expect(changed.slope).toBe(1);
  expect(changed.intercept).toBe(3);
  expect(changed.residual).toBe(-2);
});
