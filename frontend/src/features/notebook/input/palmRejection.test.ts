import { describe, expect, it } from "vitest";

import {
  PALM_REJECTION_MS,
  PEN_PRESSURE_CEILING,
  PEN_PRESSURE_FLOOR,
  isBarrelPointer,
  isEraserPointer,
  normalizePressure,
  shouldIgnoreTouch,
} from "./palmRejection.ts";

describe("shouldIgnoreTouch", () => {
  it("ignores touch while the pen is down", () => {
    expect(shouldIgnoreTouch({ penDown: true, lastPenEventAt: 0 }, 10_000)).toBe(true);
  });

  it("ignores touch within the grace window after the pen lifts", () => {
    expect(shouldIgnoreTouch({ penDown: false, lastPenEventAt: 1000 }, 1000 + 499)).toBe(true);
  });

  it("accepts touch once the grace window has passed", () => {
    const now = 1000 + PALM_REJECTION_MS;
    expect(shouldIgnoreTouch({ penDown: false, lastPenEventAt: 1000 }, now)).toBe(false);
  });

  it("accepts touch when no pen was ever seen", () => {
    expect(shouldIgnoreTouch({ penDown: false, lastPenEventAt: null }, 5)).toBe(false);
  });
});

describe("isEraserPointer", () => {
  it("detects the eraser end via buttons bit 32", () => {
    expect(isEraserPointer({ pointerType: "pen", button: 0, buttons: 33 })).toBe(true);
  });

  it("detects the eraser end via button 5", () => {
    expect(isEraserPointer({ pointerType: "pen", button: 5, buttons: 0 })).toBe(true);
  });

  it("does not treat a normal pen tip or a mouse as eraser", () => {
    expect(isEraserPointer({ pointerType: "pen", button: 0, buttons: 1 })).toBe(false);
    expect(isEraserPointer({ pointerType: "mouse", button: 0, buttons: 32 })).toBe(false);
  });
});

describe("isBarrelPointer", () => {
  it("detects the pen barrel button on press and while held with the tip down", () => {
    expect(isBarrelPointer({ pointerType: "pen", button: 2, buttons: 2 })).toBe(true);
    expect(isBarrelPointer({ pointerType: "pen", button: -1, buttons: 3 })).toBe(true);
  });

  it("ignores a plain pen tip, the eraser button, and a mouse right-click", () => {
    expect(isBarrelPointer({ pointerType: "pen", button: 0, buttons: 1 })).toBe(false);
    expect(isBarrelPointer({ pointerType: "pen", button: 5, buttons: 32 })).toBe(false);
    expect(isBarrelPointer({ pointerType: "mouse", button: 2, buttons: 2 })).toBe(false);
  });
});

describe("normalizePressure", () => {
  it("keeps the faintest pen contact (including raw 0 mid-stroke) at the floor width", () => {
    expect(normalizePressure("pen", 0)).toBe(PEN_PRESSURE_FLOOR);
    expect(normalizePressure("pen", -0.1)).toBe(PEN_PRESSURE_FLOOR);
  });

  it("lifts light writing well above the floor so it stays legible", () => {
    // Measured light writing on the T14s pen: ~0.005 raw.
    expect(normalizePressure("pen", 0.005)).toBeGreaterThan(PEN_PRESSURE_FLOOR + 0.05);
  });

  it("increases monotonically with pressure up to the ceiling", () => {
    const samples = [0, 0.005, 0.02, 0.1, 0.2, PEN_PRESSURE_CEILING].map((raw) =>
      normalizePressure("pen", raw),
    );
    samples.slice(1).forEach((value, index) => expect(value).toBeGreaterThan(samples[index] ?? 1));
  });

  it("reaches full width at the ceiling and clamps above it", () => {
    expect(normalizePressure("pen", PEN_PRESSURE_CEILING)).toBe(1);
    expect(normalizePressure("pen", 0.9)).toBe(1);
  });

  it("uses a constant 0.5 for mouse and touch", () => {
    expect(normalizePressure("mouse", 0.5)).toBe(0.5);
    expect(normalizePressure("touch", 0)).toBe(0.5);
  });
});
