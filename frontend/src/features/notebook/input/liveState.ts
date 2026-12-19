// Transient, per-frame interaction state shared by the gesture handlers and the canvas painter.
// Kept in a ref (not React state) so pointer events never trigger React renders.
import type { Point2, Stroke } from "../model/types.ts";

export interface LiveState {
  liveStroke: Stroke | null;
  eraserPath: Point2[] | null;
  lassoPath: Point2[] | null;
  /** Strokes hidden while the eraser drags (committed as one remove command on pen lift). */
  hiddenIds: Set<string>;
  selectionIds: Set<string>;
  moveDelta: Point2;
  scrollY: number;
}

export const createLiveState = (): LiveState => ({
  liveStroke: null,
  eraserPath: null,
  lassoPath: null,
  hiddenIds: new Set(),
  selectionIds: new Set(),
  moveDelta: { x: 0, y: 0 },
  scrollY: 0,
});
