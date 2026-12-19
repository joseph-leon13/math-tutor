import type { Assignment } from "./api.ts";

export const DRILL_MS = 30 * 60 * 1000;

// Change topics only between problems. Never interrupt someone writing a step.
export function drillSlot(elapsed: number, count: number) {
  if (elapsed >= DRILL_MS || !count) return undefined;
  return Math.floor((Math.max(0, elapsed) * count) / DRILL_MS);
}

export function nextDrill(plan: Assignment[], elapsed: number) {
  const slot = drillSlot(elapsed, plan.length);
  return slot === undefined ? undefined : plan[slot];
}
