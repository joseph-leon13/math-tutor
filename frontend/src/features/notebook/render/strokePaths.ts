// Stroke outline generation (perfect-freehand) with a per-stroke Path2D cache. Strokes are
// immutable, so the WeakMap entry stays valid for the stroke's lifetime.
import { getStroke } from "perfect-freehand";

import type { Stroke } from "../model/types.ts";

const pathCache = new WeakMap<Stroke, Path2D>();

const outlineToPath = (outline: number[][]): Path2D => {
  const path = new Path2D();
  const first = outline[0];
  if (!first) return path;

  // Quadratic midpoints give a smooth closed outline (perfect-freehand's recommended recipe).
  path.moveTo(first[0] ?? 0, first[1] ?? 0);
  for (let i = 0; i < outline.length; i++) {
    const current = outline[i];
    const next = outline[(i + 1) % outline.length];
    if (!current || !next) continue;

    path.quadraticCurveTo(
      current[0] ?? 0,
      current[1] ?? 0,
      ((current[0] ?? 0) + (next[0] ?? 0)) / 2,
      ((current[1] ?? 0) + (next[1] ?? 0)) / 2,
    );
  }
  path.closePath();

  return path;
};

export const buildStrokePath = (stroke: Stroke): Path2D => {
  const cached = pathCache.get(stroke);
  if (cached) return cached;

  // A lone tap has one point; duplicate it so perfect-freehand emits a dot.
  const first = stroke.points[0];
  const inputPoints =
    stroke.points.length === 1 && first ? [first, { ...first, x: first.x + 0.01 }] : stroke.points;
  const isHighlighter = stroke.tool === "highlighter";
  const outline = getStroke(
    inputPoints.map((point) => [point.x, point.y, point.pressure]),
    {
      size: stroke.width,
      // With the pressure curve in palmRejection.ts, 0.7 makes a heavy stroke ~3x the width of a
      // light one on the T14s pen (0.5 gave ~1.7x, and light vs heavy looked the same).
      thinning: isHighlighter ? 0 : 0.7,
      smoothing: 0.5,
      // Streamline pulls each point toward the previous one; on the T14s pen a light, quick stroke
      // has only 2–6 points, so a high value visibly shortens it. Keep pen streamline low.
      streamline: isHighlighter ? 0.6 : 0.2,
      simulatePressure: false,
      // Without `last`, perfect-freehand stops short of the final input point, which trimmed most
      // of a short stroke. The outline always ends where the pen actually is.
      last: true,
    },
  );
  const path = outlineToPath(outline);
  pathCache.set(stroke, path);

  return path;
};
