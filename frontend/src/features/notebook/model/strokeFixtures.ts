// Test fixture: builds a pen stroke from [x, y] pairs.
import type { Stroke } from "./types.ts";

export const makeStroke = (id: string, coords: [number, number][], width = 2): Stroke => ({
  id,
  tool: "pen",
  color: "ink",
  width,
  points: coords.map(([x, y], index) => ({ x, y, pressure: 0.5, t: index })),
});
