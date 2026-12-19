import { describe, expect, it } from "vitest";

import {
  pointInPolygon,
  pointsBounds,
  segmentDistance,
  strokeBounds,
  strokeTouchesPath,
  strokesBounds,
} from "./geometry.ts";
import { makeStroke } from "./strokeFixtures.ts";

describe("bounds", () => {
  it("computes point bounds and null for empty", () => {
    expect(pointsBounds([])).toBeNull();
    expect(
      pointsBounds([
        { x: 3, y: 9 },
        { x: -1, y: 4 },
      ]),
    ).toEqual({
      minX: -1,
      minY: 4,
      maxX: 3,
      maxY: 9,
    });
  });

  it("includes half the line width in stroke bounds", () => {
    const stroke = makeStroke(
      "a",
      [
        [10, 10],
        [20, 30],
      ],
      4,
    );
    expect(strokeBounds(stroke)).toEqual({ minX: 8, minY: 8, maxX: 22, maxY: 32 });
  });

  it("unions strokes with padding", () => {
    const strokes = [
      makeStroke(
        "a",
        [
          [0, 0],
          [10, 10],
        ],
        0,
      ),
      makeStroke(
        "b",
        [
          [20, 5],
          [30, 40],
        ],
        0,
      ),
    ];
    expect(strokesBounds(strokes, 5)).toEqual({ minX: -5, minY: -5, maxX: 35, maxY: 45 });
    expect(strokesBounds([], 5)).toBeNull();
  });
});

describe("pointInPolygon", () => {
  const square = [
    { x: 0, y: 0 },
    { x: 10, y: 0 },
    { x: 10, y: 10 },
    { x: 0, y: 10 },
  ];

  it("detects inside and outside points", () => {
    expect(pointInPolygon({ x: 5, y: 5 }, square)).toBe(true);
    expect(pointInPolygon({ x: 15, y: 5 }, square)).toBe(false);
  });

  it("handles concave polygons", () => {
    const concave = [
      { x: 0, y: 0 },
      { x: 10, y: 0 },
      { x: 10, y: 10 },
      { x: 5, y: 4 },
      { x: 0, y: 10 },
    ];
    expect(pointInPolygon({ x: 5, y: 8 }, concave)).toBe(false);
    expect(pointInPolygon({ x: 5, y: 2 }, concave)).toBe(true);
  });
});

describe("segmentDistance", () => {
  it("is zero for crossing segments", () => {
    expect(
      segmentDistance({ x: 0, y: 0 }, { x: 10, y: 10 }, { x: 0, y: 10 }, { x: 10, y: 0 }),
    ).toBe(0);
  });

  it("measures parallel gaps", () => {
    expect(segmentDistance({ x: 0, y: 0 }, { x: 10, y: 0 }, { x: 0, y: 3 }, { x: 10, y: 3 })).toBe(
      3,
    );
  });

  it("handles degenerate (point) segments", () => {
    expect(segmentDistance({ x: 0, y: 0 }, { x: 0, y: 0 }, { x: 3, y: 4 }, { x: 3, y: 4 })).toBe(5);
  });
});

describe("strokeTouchesPath", () => {
  const horizontal = makeStroke(
    "h",
    [
      [0, 50],
      [100, 50],
    ],
    2,
  );

  it("hits when the eraser path crosses the stroke", () => {
    expect(
      strokeTouchesPath(
        horizontal,
        [
          { x: 50, y: 0 },
          { x: 50, y: 100 },
        ],
        4,
      ),
    ).toBe(true);
  });

  it("hits when the path passes within radius + half width", () => {
    expect(
      strokeTouchesPath(
        horizontal,
        [
          { x: 50, y: 44 },
          { x: 60, y: 44 },
        ],
        5,
      ),
    ).toBe(true);
  });

  it("misses when the path stays farther away", () => {
    expect(
      strokeTouchesPath(
        horizontal,
        [
          { x: 50, y: 30 },
          { x: 60, y: 30 },
        ],
        5,
      ),
    ).toBe(false);
  });

  it("works for a single-point eraser path and a single-point stroke", () => {
    const dot = makeStroke("d", [[10, 10]], 4);
    expect(strokeTouchesPath(dot, [{ x: 12, y: 10 }], 3)).toBe(true);
    expect(strokeTouchesPath(dot, [{ x: 40, y: 10 }], 3)).toBe(false);
  });
});
