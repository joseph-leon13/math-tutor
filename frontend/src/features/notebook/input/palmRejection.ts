// Pure input-classification rules: palm rejection, pen button detection, pressure scaling.

/** Touch input is ignored for this long after the last pen event (palm resting while writing). */
export const PALM_REJECTION_MS = 500;

export interface PenActivity {
  /** A pen pointer is currently down (or hovering in range). */
  penDown: boolean;
  /** performance.now()-style timestamp of the last pen event; null if none yet. */
  lastPenEventAt: number | null;
}

export const shouldIgnoreTouch = (activity: PenActivity, now: number): boolean => {
  if (activity.penDown) return true;
  if (activity.lastPenEventAt === null) return false;

  return now - activity.lastPenEventAt < PALM_REJECTION_MS;
};

export interface PointerKindInput {
  pointerType: string;
  button: number;
  buttons: number;
}

/**
 * The pen's eraser reports buttons bit 32 on press (button 5 on the transition event). On the
 * T14s 2-in-1 pen this is a side button, not a reversed tip (verified on hardware 2026-12-18).
 */
export const isEraserPointer = ({ pointerType, button, buttons }: PointerKindInput): boolean =>
  pointerType === "pen" && ((buttons & 32) !== 0 || button === 5);

/**
 * The pen's other side (barrel) button arrives as a right-click: button 2 on press, buttons
 * bit 2 while held (bit 1 also set once the tip touches). Held, it acts as the lasso tool.
 */
export const isBarrelPointer = ({ pointerType, button, buttons }: PointerKindInput): boolean =>
  pointerType === "pen" && ((buttons & 2) !== 0 || button === 2);

/**
 * Raw pen pressure at which a stroke reaches full width. The T14s 2-in-1's Wacom HID pen under
 * Chromium/Wayland reports a narrow range: measured 2026-12-18, a hard press peaked at 0.315
 * and normal writing sat around 0.10. Without rescaling, pressing harder barely changed width.
 */
export const PEN_PRESSURE_CEILING = 0.3;

/**
 * Lowest normalized pen pressure. Light writing on this pen reads ~0.005 raw, which a linear map
 * draws hair-thin and broken-looking; every pen stroke keeps at least this much width.
 */
export const PEN_PRESSURE_FLOOR = 0.12;

/** Exponent < 1 lifts the light end of the curve so faint strokes stay legible. */
export const PEN_PRESSURE_GAMMA = 0.6;

/**
 * Pen pressure is mapped onto floor..1 over the pen's real range (raw 0..ceiling) with a curve
 * that favors light writing. A raw 0 mid-stroke is the faintest contact, not "no data", so it
 * maps to the floor. Mouse (0.5 while pressed) and touch (often 0) get a constant.
 */
export const normalizePressure = (pointerType: string, pressure: number): number => {
  if (pointerType !== "pen") return 0.5;

  const linear = Math.min(Math.max(pressure, 0) / PEN_PRESSURE_CEILING, 1);

  return PEN_PRESSURE_FLOOR + (1 - PEN_PRESSURE_FLOOR) * linear ** PEN_PRESSURE_GAMMA;
};
