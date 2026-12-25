import { expect, it } from "vitest";
import { related } from "./related";

it("ranks specific terminology above incidental mentions and returns worked examples", () => {
  const matches = related("  INPUT layer ");
  expect(matches[0]?.chapter.skill).toBe("nn.pixels");
  expect(matches[0]?.chapter.steps.length).toBeGreaterThan(0);
  expect(matches.length).toBeLessThanOrEqual(6);
});
it("requires meaningful search input", () => {
  expect(related("what the ???")).toEqual([]);
  expect(related("nonexistentword1234567")).toEqual([]);
});
