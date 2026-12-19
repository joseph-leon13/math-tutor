import { describe, expect, it } from "vitest";

import { makeStroke } from "./strokeFixtures.ts";
import { findErasedStrokeIds, selectStrokesInPolygon, translateStroke } from "./strokeOps.ts";

describe("translateStroke", () => {
  it("moves every point without mutating the original", () => {
    const stroke = makeStroke("a", [
      [1, 1],
      [2, 2],
    ]);
    const moved = translateStroke(stroke, 10, -1);
    expect(moved.points.map((p) => [p.x, p.y])).toEqual([
      [11, 0],
      [12, 1],
    ]);
    expect(stroke.points[0]?.x).toBe(1);
  });
});

describe("findErasedStrokeIds", () => {
  it("returns only the strokes the eraser touches", () => {
    const strokes = [
      makeStroke("near", [
        [0, 0],
        [100, 0],
      ]),
      makeStroke("far", [
        [0, 200],
        [100, 200],
      ]),
    ];
    expect(
      findErasedStrokeIds(
        strokes,
        [
          { x: 50, y: -10 },
          { x: 50, y: 10 },
        ],
        5,
      ),
    ).toEqual(["near"]);
  });
});

describe("selectStrokesInPolygon", () => {
  const lasso = [
    { x: 0, y: 0 },
    { x: 100, y: 0 },
    { x: 100, y: 100 },
    { x: 0, y: 100 },
  ];

  it("selects strokes inside and skips those outside", () => {
    const strokes = [
      makeStroke("in", [
        [10, 10],
        [50, 50],
      ]),
      makeStroke("out", [
        [200, 200],
        [300, 300],
      ]),
    ];
    expect(selectStrokesInPolygon(strokes, lasso)).toEqual(["in"]);
  });

  it("selects a stroke when at least half its points are enclosed", () => {
    const half = makeStroke("half", [
      [10, 10],
      [20, 20],
      [200, 200],
      [300, 300],
    ]);
    expect(selectStrokesInPolygon([half], lasso)).toEqual(["half"]);
    const less = makeStroke("less", [
      [10, 10],
      [200, 200],
      [300, 300],
      [400, 400],
    ]);
    expect(selectStrokesInPolygon([less], lasso)).toEqual([]);
  });

  it("selects nothing for a degenerate polygon", () => {
    const strokes = [makeStroke("a", [[10, 10]])];
    expect(
      selectStrokesInPolygon(strokes, [
        { x: 0, y: 0 },
        { x: 5, y: 5 },
      ]),
    ).toEqual([]);
  });
});
