// Export a stroke bounding-box crop as a PNG blob (Phase 3 sends this to /ink).
import { strokesBounds } from "../model/geometry.ts";
import type { Bounds, Stroke } from "../model/types.ts";
import { drawStroke } from "./drawLayers.ts";
import { EXPORT_PALETTE, type InkPalette } from "./inkPalette.ts";

export interface CropRequest {
  bounds: Bounds;
  scale: number;
}

/**
 * Crop rectangle for the given strokes: union bounds plus padding, clamped so the longest side
 * never exceeds `maxSide` output pixels (scale shrinks instead of the crop growing).
 */
export const computeCrop = (
  strokes: readonly Stroke[],
  padding = 16,
  maxSide = 1600,
): CropRequest | null => {
  const bounds = strokesBounds(strokes, padding);
  if (!bounds) return null;

  const longest = Math.max(bounds.maxX - bounds.minX, bounds.maxY - bounds.minY);

  return { bounds, scale: Math.min(2, maxSide / longest) };
};

export const exportStrokesPng = async (
  strokes: readonly Stroke[],
  palette: InkPalette = EXPORT_PALETTE,
): Promise<Blob | null> => {
  const crop = computeCrop(strokes);
  if (!crop) return null;

  const { bounds, scale } = crop;
  const canvas = document.createElement("canvas");
  canvas.width = Math.ceil((bounds.maxX - bounds.minX) * scale);
  canvas.height = Math.ceil((bounds.maxY - bounds.minY) * scale);
  const ctx = canvas.getContext("2d");
  if (!ctx) throw new Error("2D canvas context unavailable for ink export");

  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.setTransform(scale, 0, 0, scale, -bounds.minX * scale, -bounds.minY * scale);
  for (const stroke of strokes) drawStroke(ctx, stroke, palette);

  return new Promise((resolve, reject) =>
    canvas.toBlob(
      (blob) => (blob ? resolve(blob) : reject(new Error("PNG encoding failed for ink export"))),
      "image/png",
    ),
  );
};
