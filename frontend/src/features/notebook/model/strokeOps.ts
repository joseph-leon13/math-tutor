// Pure operations on stroke lists: erase hit-testing, lasso selection, translation.
import { pointInPolygon, strokeTouchesPath } from "./geometry.ts";
import type { Point2, Stroke } from "./types.ts";

/** Fraction of a stroke's points that must lie inside the lasso for the stroke to be selected. */
export const LASSO_COVERAGE = 0.5;

export const translateStroke = (stroke: Stroke, dx: number, dy: number): Stroke => ({
  ...stroke,
  points: stroke.points.map((point) => ({ ...point, x: point.x + dx, y: point.y + dy })),
});

/** Ids of strokes the eraser path touches (stroke-level erase). */
export const findErasedStrokeIds = (
  strokes: readonly Stroke[],
  path: readonly Point2[],
  radius: number,
): string[] =>
  strokes.filter((stroke) => strokeTouchesPath(stroke, path, radius)).map((stroke) => stroke.id);

/** Ids of strokes mostly enclosed by the lasso polygon. Fewer than 3 vertices selects nothing. */
export const selectStrokesInPolygon = (
  strokes: readonly Stroke[],
  polygon: readonly Point2[],
  coverage = LASSO_COVERAGE,
): string[] => {
  if (polygon.length < 3) return [];

  return strokes
    .filter((stroke) => {
      if (stroke.points.length === 0) return false;
      const insideCount = stroke.points.filter((point) => pointInPolygon(point, polygon)).length;

      return insideCount / stroke.points.length >= coverage;
    })
    .map((stroke) => stroke.id);
};
