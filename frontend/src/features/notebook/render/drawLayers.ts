// Canvas drawing for the two layers: committed strokes (redrawn only when they change) and the
// live overlay (current stroke, eraser trail, lasso, selection box) redrawn every frame.
import { boundsOverlap, strokeBounds, strokesBounds } from "../model/geometry.ts";
import type { Bounds, Point2, Stroke } from "../model/types.ts";
import type { InkPalette } from "./inkPalette.ts";
import { buildStrokePath } from "./strokePaths.ts";

export const HIGHLIGHTER_ALPHA = 0.32;

export interface ViewportInfo {
  width: number;
  height: number;
  dpr: number;
  scrollY: number;
}

export interface SelectionDraw {
  ids: ReadonlySet<string>;
  dx: number;
  dy: number;
}

const beginLayer = (ctx: CanvasRenderingContext2D, view: ViewportInfo) => {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.clearRect(0, 0, ctx.canvas.width, ctx.canvas.height);
  ctx.setTransform(view.dpr, 0, 0, view.dpr, 0, -view.scrollY * view.dpr);
};

export const drawStroke = (
  ctx: CanvasRenderingContext2D,
  stroke: Stroke,
  palette: InkPalette,
  dx = 0,
  dy = 0,
) => {
  ctx.save();
  if (dx !== 0 || dy !== 0) ctx.translate(dx, dy);
  ctx.fillStyle = palette[stroke.color];
  ctx.globalAlpha = stroke.tool === "highlighter" ? HIGHLIGHTER_ALPHA : 1;
  ctx.fill(buildStrokePath(stroke));
  ctx.restore();
};

export interface CommittedLayerInput {
  strokes: readonly Stroke[];
  hiddenIds: ReadonlySet<string>;
  selection: SelectionDraw | null;
  palette: InkPalette;
  view: ViewportInfo;
}

/** Draws highlighters first so ink always sits on top of them. Off-screen strokes are culled. */
export const drawCommittedLayer = (ctx: CanvasRenderingContext2D, input: CommittedLayerInput) => {
  const { strokes, hiddenIds, selection, palette, view } = input;
  beginLayer(ctx, view);

  const viewBounds: Bounds = {
    minX: -Infinity,
    maxX: Infinity,
    minY: view.scrollY - 40,
    maxY: view.scrollY + view.height + 40,
  };
  const visible = strokes.filter((stroke) => {
    if (hiddenIds.has(stroke.id)) return false;
    const bounds = strokeBounds(stroke);
    if (!bounds) return false;
    const shift = selection?.ids.has(stroke.id) ? selection.dy : 0;

    return boundsOverlap(
      { ...bounds, minY: bounds.minY + shift, maxY: bounds.maxY + shift },
      viewBounds,
    );
  });

  for (const tool of ["highlighter", "pen"] as const) {
    for (const stroke of visible) {
      if (stroke.tool !== tool) continue;
      const isSelected = selection?.ids.has(stroke.id) ?? false;
      drawStroke(
        ctx,
        stroke,
        palette,
        isSelected ? selection?.dx : 0,
        isSelected ? selection?.dy : 0,
      );
    }
  }
};

export interface OverlayInput {
  liveStroke: Stroke | null;
  eraserPath: readonly Point2[] | null;
  eraserRadius: number;
  lassoPath: readonly Point2[] | null;
  selectionBounds: Bounds | null;
  palette: InkPalette;
  accentColor: string;
  view: ViewportInfo;
}

export const drawOverlayLayer = (ctx: CanvasRenderingContext2D, input: OverlayInput) => {
  const { liveStroke, eraserPath, eraserRadius, lassoPath, selectionBounds, palette, view } = input;
  beginLayer(ctx, view);

  if (liveStroke) drawStroke(ctx, liveStroke, palette);

  if (eraserPath && eraserPath.length > 0) {
    const tip = eraserPath[eraserPath.length - 1];
    if (tip) {
      ctx.save();
      ctx.beginPath();
      ctx.arc(tip.x, tip.y, eraserRadius, 0, Math.PI * 2);
      ctx.strokeStyle = input.accentColor;
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.restore();
    }
  }

  if (lassoPath && lassoPath.length > 1) {
    ctx.save();
    ctx.beginPath();
    lassoPath.forEach((point, index) =>
      index === 0 ? ctx.moveTo(point.x, point.y) : ctx.lineTo(point.x, point.y),
    );
    ctx.strokeStyle = input.accentColor;
    ctx.lineWidth = 1.5;
    ctx.setLineDash([6, 5]);
    ctx.stroke();
    ctx.restore();
  }

  if (selectionBounds) {
    ctx.save();
    ctx.strokeStyle = input.accentColor;
    ctx.lineWidth = 1.5;
    ctx.setLineDash([6, 4]);
    ctx.strokeRect(
      selectionBounds.minX,
      selectionBounds.minY,
      selectionBounds.maxX - selectionBounds.minX,
      selectionBounds.maxY - selectionBounds.minY,
    );
    ctx.restore();
  }
};

/** Bounds of the selected strokes shifted by the in-progress move. */
export const selectionBoundsFor = (
  strokes: readonly Stroke[],
  selection: SelectionDraw | null,
): Bounds | null => {
  if (!selection || selection.ids.size === 0) return null;
  const bounds = strokesBounds(
    strokes.filter((stroke) => selection.ids.has(stroke.id)),
    6,
  );
  if (!bounds) return null;

  return {
    minX: bounds.minX + selection.dx,
    maxX: bounds.maxX + selection.dx,
    minY: bounds.minY + selection.dy,
    maxY: bounds.maxY + selection.dy,
  };
};
