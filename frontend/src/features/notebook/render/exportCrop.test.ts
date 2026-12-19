import { describe, expect, it } from "vitest";

import { makeStroke } from "../model/strokeFixtures.ts";
import { computeCrop } from "./exportCrop.ts";

describe("computeCrop", () => {
  it("returns null with no strokes", () => {
    expect(computeCrop([])).toBeNull();
  });

  it("pads the union bounds of all strokes", () => {
    const strokes = [
      makeStroke(
        "a",
        [
          [10, 10],
          [50, 20],
        ],
        0,
      ),
      makeStroke("b", [[30, 60]], 0),
    ];
    const crop = computeCrop(strokes, 10);
    expect(crop?.bounds).toEqual({ minX: 0, minY: 0, maxX: 60, maxY: 70 });
    expect(crop?.scale).toBe(2);
  });

  it("shrinks the scale for very large crops", () => {
    const crop = computeCrop(
      [
        makeStroke(
          "a",
          [
            [0, 0],
            [3200, 0],
          ],
          0,
        ),
      ],
      0,
      1600,
    );
    expect(crop?.scale).toBe(0.5);
  });
});
