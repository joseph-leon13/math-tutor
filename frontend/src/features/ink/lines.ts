import { pointsBounds } from "../notebook/model/geometry.ts";
import type { Stroke } from "../notebook/model/types.ts";

// Establish rows from the body of the writing first. Short marks (including primes
// and exponents) can overlap the previous row, but should never join two rows.
export function inkLines(strokes: readonly Stroke[]) {
  const parts = strokes
    .flatMap((stroke) => {
      const bounds = pointsBounds(stroke.points);
      return bounds && stroke.tool === "pen" ? [{ stroke, ...bounds }] : [];
    })
    .sort((a, b) => a.minY - b.minY);
  type Part = (typeof parts)[number];
  const rows: Part[][] = [];
  const small: Part[] = [];
  let bottom = -Infinity;
  for (const part of parts) {
    if (part.maxY - part.minY < 16) {
      small.push(part);
      continue;
    }
    if (part.minY >= bottom - 4) rows.push([]);
    rows.at(-1)?.push(part);
    bottom = Math.max(bottom, part.maxY);
  }
  // Find the nearest row within the detached-mark allowance, preferring nearby
  // letters over unrelated ink across the page. Keep every pen stroke.
  for (const mark of small) {
    let nearest: Part[] | undefined;
    let distance = Infinity;
    for (const row of rows) {
      for (const part of row) {
        const dy = Math.max(0, part.minY - mark.maxY, mark.minY - part.maxY);
        if (dy > 8) continue;
        const dx = Math.max(0, part.minX - mark.maxX, mark.minX - part.maxX);
        const score = dy + dx / 4;
        if (score < distance) {
          distance = score;
          nearest = row;
        }
      }
    }
    if (nearest) nearest.push(mark);
    else rows.push([mark]);
  }
  return rows
    .map((row) => row.sort((a, b) => a.minY - b.minY))
    .sort((a, b) => a[0]!.minY - b[0]!.minY)
    .map((row) => row.map((p) => p.stroke));
}
export function changedLine(lines: Stroke[][], before: readonly Stroke[]) {
  const old = new Set(before);
  const changed = lines.findIndex((line) => line.some((s) => !old.has(s)));
  if (changed >= 0) return changed;
  const remaining = new Set(lines.flat());
  const removed = before.find((s) => s.tool === "pen" && !remaining.has(s));
  if (!removed) return -1;
  // A prime may sit closer to the previous line than to its own baseline.
  const previousRow = inkLines(before).find((row) => row.includes(removed));
  const survivors = new Set(previousRow?.map((s) => s.id));
  return lines.findIndex((line) => line.some((s) => survivors.has(s.id)));
}

export function readingGroups(strokes: Stroke[], whole: boolean) {
  if (!whole) return inkLines(strokes);
  const ink = strokes.filter((s) => s.tool === "pen");
  return ink.length ? [ink] : [];
}
