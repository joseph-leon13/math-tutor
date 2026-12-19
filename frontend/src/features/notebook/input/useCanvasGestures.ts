// Pointer Events state machine for the notebook canvas: draw / erase / lasso / two-finger pan,
// with palm rejection. All mutable interaction state lives in refs; only committed commands and
// selection changes leave this hook.
import {
  useCallback,
  useEffect,
  useRef,
  type PointerEvent as ReactPointerEvent,
  type RefObject,
} from "react";

import { createId } from "../../../lib/createId.ts";
import { strokesBounds } from "../model/geometry.ts";
import type { PageCommand } from "../model/history.ts";
import { findErasedStrokeIds, selectStrokesInPolygon } from "../model/strokeOps.ts";
import {
  PAGE_HEIGHT,
  type InkColorKey,
  type Point2,
  type Stroke,
  type StrokePoint,
  type Tool,
} from "../model/types.ts";
import type { LiveState } from "./liveState.ts";
import {
  isBarrelPointer,
  isEraserPointer,
  normalizePressure,
  shouldIgnoreTouch,
  type PenActivity,
} from "./palmRejection.ts";
import { ERASER_RADIUS, SELECTION_HIT_PADDING, TOOL_WIDTH } from "./toolConfig.ts";

type GestureKind = "none" | "draw" | "erase" | "lassoDraw" | "lassoMove" | "pan";

interface Gesture {
  kind: GestureKind;
  pointerId: number;
  startPoint: Point2;
  panLastMidY: number;
  drawPoints: StrokePoint[];
}

const IDLE_GESTURE: Gesture = {
  kind: "none",
  pointerId: -1,
  startPoint: { x: 0, y: 0 },
  panLastMidY: 0,
  drawPoints: [],
};

/** Capture can throw (NotFoundError) if the pointer already ended; drawing must not break. */
const capturePointer = (canvas: HTMLCanvasElement, pointerId: number) => {
  try {
    canvas.setPointerCapture(pointerId);
  } catch (error) {
    console.warn("[notebook] setPointerCapture failed", error);
  }
};

export interface CanvasGestureOptions {
  penOnly: boolean;
  canvasRef: RefObject<HTMLCanvasElement | null>;
  liveRef: RefObject<LiveState>;
  tool: Tool;
  color: InkColorKey;
  getStrokes: () => readonly Stroke[];
  onCommit: (command: PageCommand) => void;
  onSelectionChange: (ids: string[]) => void;
  scrollBy: (deltaY: number) => void;
  requestPaint: () => void;
}

export const useCanvasGestures = (options: CanvasGestureOptions) => {
  const optionsRef = useRef(options);
  // Handlers read the latest options through the ref; sync it after every render.
  useEffect(() => {
    optionsRef.current = options;
  });

  const gestureRef = useRef<Gesture>(IDLE_GESTURE);
  const touchesRef = useRef(new Map<number, Point2>());
  const penRef = useRef<PenActivity>({ penDown: false, lastPenEventAt: null });

  const toPagePoint = (event: PointerEvent | ReactPointerEvent): StrokePoint => {
    const { canvasRef, liveRef } = optionsRef.current;
    const rect = canvasRef.current?.getBoundingClientRect();
    const y = event.clientY - (rect?.top ?? 0) + liveRef.current.scrollY;

    return {
      x: event.clientX - (rect?.left ?? 0),
      y: Math.min(Math.max(y, 0), PAGE_HEIGHT),
      pressure: normalizePressure(event.pointerType, event.pressure),
      t: Math.round(performance.timeOrigin + event.timeStamp),
    };
  };

  const resetGesture = useCallback(() => {
    gestureRef.current = IDLE_GESTURE;
  }, []);

  /** Drops any in-progress stroke/erase/lasso without committing (palm landed, second finger). */
  const cancelGesture = useCallback(() => {
    const { liveRef, requestPaint } = optionsRef.current;
    const live = liveRef.current;
    live.liveStroke = null;
    live.eraserPath = null;
    live.lassoPath = null;
    live.hiddenIds = new Set();
    live.moveDelta = { x: 0, y: 0 };
    resetGesture();
    requestPaint();
  }, [resetGesture]);

  const touchMidY = () => {
    const touches = [...touchesRef.current.values()];

    return touches.reduce((sum, touch) => sum + touch.y, 0) / Math.max(touches.length, 1);
  };

  const eraseAlong = (path: Point2[]) => {
    const { liveRef, getStrokes } = optionsRef.current;
    const live = liveRef.current;
    const candidates = getStrokes().filter((stroke) => !live.hiddenIds.has(stroke.id));
    const hit = findErasedStrokeIds(candidates, path, ERASER_RADIUS);
    if (hit.length > 0) live.hiddenIds = new Set([...live.hiddenIds, ...hit]);
  };

  const selectionContains = (point: Point2): boolean => {
    const { liveRef, getStrokes } = optionsRef.current;
    const ids = liveRef.current.selectionIds;
    if (ids.size === 0) return false;

    const bounds = strokesBounds(
      getStrokes().filter((stroke) => ids.has(stroke.id)),
      SELECTION_HIT_PADDING,
    );

    return (
      bounds !== null &&
      point.x >= bounds.minX &&
      point.x <= bounds.maxX &&
      point.y >= bounds.minY &&
      point.y <= bounds.maxY
    );
  };

  const startToolGesture = (event: ReactPointerEvent, point: StrokePoint) => {
    const { liveRef, color, onSelectionChange } = optionsRef.current;
    // Holding the pen's barrel button lassoes regardless of the toolbar tool.
    const tool = isBarrelPointer(event.nativeEvent) ? "lasso" : optionsRef.current.tool;
    const live = liveRef.current;
    const base = { pointerId: event.pointerId, startPoint: point, panLastMidY: 0 };

    if (isEraserPointer(event.nativeEvent) || tool === "eraser") {
      live.eraserPath = [point];
      live.hiddenIds = new Set();
      eraseAlong([point]);
      gestureRef.current = { ...base, kind: "erase", drawPoints: [] };

      return;
    }

    // A press inside an existing selection drags it with any tool (pen tip included); a press
    // outside falls through and clears the selection.
    if (selectionContains(point)) {
      live.moveDelta = { x: 0, y: 0 };
      gestureRef.current = { ...base, kind: "lassoMove", drawPoints: [] };

      return;
    }

    if (tool === "lasso") {
      live.selectionIds = new Set();
      onSelectionChange([]);
      live.lassoPath = [point];
      gestureRef.current = { ...base, kind: "lassoDraw", drawPoints: [] };

      return;
    }

    live.selectionIds = new Set();
    onSelectionChange([]);
    const drawPoints = [point];
    live.liveStroke = { id: createId(), tool, color, width: TOOL_WIDTH[tool], points: drawPoints };
    gestureRef.current = { ...base, kind: "draw", drawPoints };
  };

  const onPointerDown = (event: ReactPointerEvent<HTMLCanvasElement>) => {
    const now = performance.now();
    const canvas = optionsRef.current.canvasRef.current;
    if (!canvas) return;

    if (event.pointerType === "pen") {
      penRef.current = { penDown: true, lastPenEventAt: now };
      touchesRef.current.clear();
      // A palm/finger gesture already underway loses to the pen.
      if (gestureRef.current.kind !== "none") cancelGesture();
    } else if (event.pointerType === "touch") {
      if (shouldIgnoreTouch(penRef.current, now)) return;

      touchesRef.current.set(event.pointerId, { x: event.clientX, y: event.clientY });
      capturePointer(canvas, event.pointerId);
      if (touchesRef.current.size >= 2) {
        cancelGesture();
        gestureRef.current = { ...IDLE_GESTURE, kind: "pan", panLastMidY: touchMidY() };

        return;
      }
      if (optionsRef.current.penOnly) return;
    } else if (event.button !== 0 || optionsRef.current.penOnly) {
      return;
    }

    if (event.pointerType !== "touch") capturePointer(canvas, event.pointerId);
    if (gestureRef.current.kind !== "none") return;

    startToolGesture(event, toPagePoint(event));
    optionsRef.current.requestPaint();
  };

  const onPointerMove = (event: ReactPointerEvent<HTMLCanvasElement>) => {
    if (event.pointerType === "pen") {
      penRef.current = { ...penRef.current, lastPenEventAt: performance.now() };
    }
    if (touchesRef.current.has(event.pointerId)) {
      touchesRef.current.set(event.pointerId, { x: event.clientX, y: event.clientY });
    }

    const gesture = gestureRef.current;
    if (gesture.kind === "none") return;

    const { liveRef, requestPaint, scrollBy } = optionsRef.current;
    const live = liveRef.current;

    if (gesture.kind === "pan") {
      if (event.pointerType !== "touch") return;
      const mid = touchMidY();
      scrollBy(gesture.panLastMidY - mid);
      gesture.panLastMidY = mid;

      return;
    }
    if (event.pointerId !== gesture.pointerId) return;

    const coalesced = event.nativeEvent.getCoalescedEvents?.() ?? [];
    const samples = coalesced.length > 0 ? coalesced : [event.nativeEvent];
    for (const sample of samples) {
      const point = toPagePoint(sample);
      if (gesture.kind === "draw" && live.liveStroke) {
        gesture.drawPoints.push(point);
        live.liveStroke = { ...live.liveStroke, points: gesture.drawPoints };
      } else if (gesture.kind === "erase" && live.eraserPath) {
        const previous = live.eraserPath[live.eraserPath.length - 1] ?? point;
        live.eraserPath.push(point);
        eraseAlong([previous, point]);
      } else if (gesture.kind === "lassoDraw" && live.lassoPath) {
        live.lassoPath.push(point);
      } else if (gesture.kind === "lassoMove") {
        live.moveDelta = { x: point.x - gesture.startPoint.x, y: point.y - gesture.startPoint.y };
      }
    }
    requestPaint();
  };

  const finishGesture = (gesture: Gesture) => {
    const { liveRef, getStrokes, onCommit, onSelectionChange, requestPaint } = optionsRef.current;
    const live = liveRef.current;

    if (gesture.kind === "draw" && live.liveStroke) {
      const { id, tool, color, width } = live.liveStroke;
      onCommit({
        type: "add",
        stroke: { id, tool, color, width, points: [...gesture.drawPoints] },
      });
    } else if (gesture.kind === "erase") {
      const removed = getStrokes()
        .map((stroke, index) => ({ stroke, index }))
        .filter((entry) => live.hiddenIds.has(entry.stroke.id));
      live.eraserPath = null;
      if (removed.length > 0) onCommit({ type: "remove", removed });
      else live.hiddenIds = new Set();
    } else if (gesture.kind === "lassoDraw" && live.lassoPath) {
      const ids = selectStrokesInPolygon(getStrokes(), live.lassoPath);
      live.selectionIds = new Set(ids);
      live.lassoPath = null;
      onSelectionChange(ids);
    } else if (gesture.kind === "lassoMove") {
      const { x: dx, y: dy } = live.moveDelta;
      if (Math.abs(dx) >= 1 || Math.abs(dy) >= 1) {
        onCommit({ type: "move", ids: [...live.selectionIds], dx, dy });
      } else {
        live.moveDelta = { x: 0, y: 0 };
      }
    }
    requestPaint();
  };

  const releaseCapture = (event: ReactPointerEvent<HTMLCanvasElement>) => {
    const canvas = optionsRef.current.canvasRef.current;
    if (canvas?.hasPointerCapture(event.pointerId)) canvas.releasePointerCapture(event.pointerId);
  };

  const onPointerUp = (event: ReactPointerEvent<HTMLCanvasElement>) => {
    if (event.pointerType === "pen") {
      penRef.current = { penDown: false, lastPenEventAt: performance.now() };
    }
    touchesRef.current.delete(event.pointerId);
    releaseCapture(event);

    const gesture = gestureRef.current;
    if (gesture.kind === "pan") {
      if (touchesRef.current.size === 0) resetGesture();
      else gesture.panLastMidY = touchMidY();

      return;
    }
    if (gesture.kind === "none" || event.pointerId !== gesture.pointerId) return;

    resetGesture();
    finishGesture(gesture);
  };

  const onPointerCancel = (event: ReactPointerEvent<HTMLCanvasElement>) => {
    if (event.pointerType === "pen") {
      penRef.current = { penDown: false, lastPenEventAt: performance.now() };
    }
    touchesRef.current.delete(event.pointerId);
    releaseCapture(event);

    const gesture = gestureRef.current;
    if (gesture.kind === "pan" && touchesRef.current.size > 0) return;
    if (gesture.kind === "pan" || event.pointerId === gesture.pointerId) cancelGesture();
  };

  return { onPointerDown, onPointerMove, onPointerUp, onPointerCancel };
};
