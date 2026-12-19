// Pure 2D geometry for strokes: bounding boxes, point-in-polygon, segment distances.
import type { Bounds, Point2, Stroke } from "./types.ts";

export const pointsBounds = (points: readonly Point2[]): Bounds | null => {
  const first = points[0];
  if (!first) return null;

  const bounds: Bounds = { minX: first.x, minY: first.y, maxX: first.x, maxY: first.y };
  for (const point of points) {
    if (point.x < bounds.minX) bounds.minX = point.x;
    if (point.y < bounds.minY) bounds.minY = point.y;
    if (point.x > bounds.maxX) bounds.maxX = point.x;
    if (point.y > bounds.maxY) bounds.maxY = point.y;
  }

  return bounds;
};

export const expandBounds = (bounds: Bounds, padding: number): Bounds => ({
  minX: bounds.minX - padding,
  minY: bounds.minY - padding,
  maxX: bounds.maxX + padding,
  maxY: bounds.maxY + padding,
});

export const unionBounds = (a: Bounds, b: Bounds): Bounds => ({
  minX: Math.min(a.minX, b.minX),
  minY: Math.min(a.minY, b.minY),
  maxX: Math.max(a.maxX, b.maxX),
  maxY: Math.max(a.maxY, b.maxY),
});

export const boundsOverlap = (a: Bounds, b: Bounds): boolean =>
  a.minX <= b.maxX && a.maxX >= b.minX && a.minY <= b.maxY && a.maxY >= b.minY;

/** Bounds of one stroke including half its line width. Null for a stroke without points. */
export const strokeBounds = (stroke: Stroke): Bounds | null => {
  const bounds = pointsBounds(stroke.points);

  return bounds ? expandBounds(bounds, stroke.width / 2) : null;
};

/** Union bounding box of many strokes plus padding; null when there is nothing to bound. */
export const strokesBounds = (strokes: readonly Stroke[], padding = 0): Bounds | null => {
  let union: Bounds | null = null;
  for (const stroke of strokes) {
    const bounds = strokeBounds(stroke);
    if (bounds) union = union ? unionBounds(union, bounds) : bounds;
  }

  return union ? expandBounds(union, padding) : null;
};

/** Even-odd ray casting. */
export const pointInPolygon = (point: Point2, polygon: readonly Point2[]): boolean => {
  let inside = false;
  for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
    const a = polygon[i];
    const b = polygon[j];
    if (!a || !b) continue;

    const crosses =
      a.y > point.y !== b.y > point.y &&
      point.x < ((b.x - a.x) * (point.y - a.y)) / (b.y - a.y) + a.x;
    if (crosses) inside = !inside;
  }

  return inside;
};

export const distancePointToSegment = (point: Point2, a: Point2, b: Point2): number => {
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const lengthSquared = dx * dx + dy * dy;
  if (lengthSquared === 0) return Math.hypot(point.x - a.x, point.y - a.y);

  const t = Math.max(0, Math.min(1, ((point.x - a.x) * dx + (point.y - a.y) * dy) / lengthSquared));

  return Math.hypot(point.x - (a.x + t * dx), point.y - (a.y + t * dy));
};

const cross = (o: Point2, a: Point2, b: Point2): number =>
  (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x);

const segmentsIntersect = (a1: Point2, a2: Point2, b1: Point2, b2: Point2): boolean => {
  const d1 = cross(b1, b2, a1);
  const d2 = cross(b1, b2, a2);
  const d3 = cross(a1, a2, b1);
  const d4 = cross(a1, a2, b2);

  return d1 * d2 < 0 && d3 * d4 < 0;
};

/** Minimum distance between two segments (0 when they cross). Degenerate segments allowed. */
export const segmentDistance = (a1: Point2, a2: Point2, b1: Point2, b2: Point2): number => {
  if (segmentsIntersect(a1, a2, b1, b2)) return 0;

  return Math.min(
    distancePointToSegment(a1, b1, b2),
    distancePointToSegment(a2, b1, b2),
    distancePointToSegment(b1, a1, a2),
    distancePointToSegment(b2, a1, a2),
  );
};

/**
 * True when the swept eraser path (a circle of `radius` dragged along `path`) touches the stroke.
 * A single-point path or stroke is treated as a zero-length segment.
 */
export const strokeTouchesPath = (
  stroke: Stroke,
  path: readonly Point2[],
  radius: number,
): boolean => {
  const reach = radius + stroke.width / 2;
  const strokeBox = strokeBounds(stroke);
  const pathBox = pointsBounds(path);
  if (!strokeBox || !pathBox || !boundsOverlap(strokeBox, expandBounds(pathBox, radius))) {
    return false;
  }

  const strokeSegmentCount = Math.max(1, stroke.points.length - 1);
  const pathSegmentCount = Math.max(1, path.length - 1);
  for (let i = 0; i < strokeSegmentCount; i++) {
    const s1 = stroke.points[i];
    const s2 = stroke.points[i + 1] ?? s1;
    if (!s1 || !s2) continue;

    for (let j = 0; j < pathSegmentCount; j++) {
      const p1 = path[j];
      const p2 = path[j + 1] ?? p1;
      if (!p1 || !p2) continue;
      if (segmentDistance(s1, s2, p1, p2) <= reach) return true;
    }
  }

  return false;
};
