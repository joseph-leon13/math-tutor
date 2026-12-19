import { expect, it } from "vitest";
import { answerRows } from "./answers.ts";

it("preserves rectangular matrices in row order", () => {
  expect(answerRows(["1", "1/2", "1.5", "0", "0", "0"], 2, 3, 1)).toEqual([
    ["1", "1/2", "1.5"],
    ["0", "0", "0"],
  ]);
});
it("joins the SVD matrices horizontally without transposing Vᵀ", () => {
  expect(answerRows(["a", "b", "c", "d", "3", "0", "0", "2", "e", "f", "g", "h"], 2, 6, 3)).toEqual(
    [
      ["a", "b", "3", "0", "e", "f"],
      ["c", "d", "0", "2", "g", "h"],
    ],
  );
});
it("rejects incomplete groups", () => {
  expect(() => answerRows(["0"], 1, 2, 1)).toThrow();
  expect(() => answerRows(["1", "2", "3"], 1, 3, 2)).toThrow();
});
