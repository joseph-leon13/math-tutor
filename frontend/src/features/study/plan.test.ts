import { expect, it } from "vitest";
import { drillSlot } from "./plan.ts";
it("moves between study blocks without extending the drill", () => {
  expect(drillSlot(0, 0)).toBeUndefined();
  expect(drillSlot(-1, 3)).toBe(0);
  expect(drillSlot(599999, 3)).toBe(0);
  expect(drillSlot(600000, 3)).toBe(1);
  expect(drillSlot(1799999, 3)).toBe(2);
  expect(drillSlot(1800000, 3)).toBeUndefined();
});
