// Stroke model shared by every notebook module. Coordinates are page coordinates (CSS px at
// 1x zoom), independent of screen size and devicePixelRatio.

export type InkColorKey = "ink" | "text" | "warn";
export type DrawTool = "pen" | "highlighter";
export type Tool = DrawTool | "eraser" | "lasso";

export interface StrokePoint {
  x: number;
  y: number;
  /** 0..1. Mouse/touch (no real pressure) use a constant 0.5. */
  pressure: number;
  /** Milliseconds since epoch (event timeStamp mapped to wall-clock). */
  t: number;
}

export interface Stroke {
  id: string;
  tool: DrawTool;
  /** Token key, resolved to a CSS color at render time so strokes follow the theme. */
  color: InkColorKey;
  width: number;
  points: StrokePoint[];
}

export interface Point2 {
  x: number;
  y: number;
}

export interface Bounds {
  minX: number;
  minY: number;
  maxX: number;
  maxY: number;
}

export const PAGE_HEIGHT = 3200;
