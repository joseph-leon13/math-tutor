// Tool dimensions in page pixels.
import type { DrawTool } from "../model/types.ts";

export const TOOL_WIDTH: Record<DrawTool, number> = {
  pen: 4,
  highlighter: 20,
};

export const ERASER_RADIUS = 10;

/** Lasso drag handle: pointer must land within the selection box plus this margin. */
export const SELECTION_HIT_PADDING = 10;
