// The ink surface: dot-grid paper + a committed-strokes canvas + a live overlay canvas.
// Pointer input is handled by useCanvasGestures; this component owns sizing, scrolling and
// painting (rAF-coalesced, committed layer only redrawn when its inputs actually change).
import {
  useCallback,
  useEffect,
  useLayoutEffect,
  useRef,
  type ReactNode,
  type WheelEvent,
} from "react";

import { useCanvasGestures } from "../input/useCanvasGestures.ts";
import { createLiveState } from "../input/liveState.ts";
import { ERASER_RADIUS } from "../input/toolConfig.ts";
import type { PageCommand } from "../model/history.ts";
import { PAGE_HEIGHT, type InkColorKey, type Stroke, type Tool } from "../model/types.ts";
import {
  drawCommittedLayer,
  drawOverlayLayer,
  selectionBoundsFor,
  type SelectionDraw,
  type ViewportInfo,
} from "../render/drawLayers.ts";
import { readInkPalette, type InkPalette } from "../render/inkPalette.ts";
import styles from "./NotebookCanvas.module.css";

interface NotebookCanvasProps {
  strokes: Stroke[];
  tool: Tool;
  color: InkColorKey;
  /** Changing theme re-resolves ink colors from the CSS variables. */
  theme: string;
  onCommit: (command: PageCommand) => void;
  onSelectionChange: (ids: string[]) => void;
  children?: ReactNode;
}

interface CommittedSignature {
  strokes: Stroke[];
  hiddenIds: Set<string>;
  selectionIds: Set<string>;
  moveDelta: unknown;
  scrollY: number;
  width: number;
  height: number;
  dpr: number;
  palette: InkPalette;
}

const isSameSignature = (a: CommittedSignature | null, b: CommittedSignature): boolean =>
  a !== null &&
  a.strokes === b.strokes &&
  a.hiddenIds === b.hiddenIds &&
  a.selectionIds === b.selectionIds &&
  a.moveDelta === b.moveDelta &&
  a.scrollY === b.scrollY &&
  a.width === b.width &&
  a.height === b.height &&
  a.dpr === b.dpr &&
  a.palette === b.palette;

export const NotebookCanvas = ({
  strokes,
  tool,
  color,
  theme,
  onCommit,
  onSelectionChange,
  children,
}: NotebookCanvasProps) => {
  const paperRef = useRef<HTMLDivElement>(null);
  const committedCanvasRef = useRef<HTMLCanvasElement>(null);
  const overlayCanvasRef = useRef<HTMLCanvasElement>(null);
  const liveRef = useRef(createLiveState());
  const strokesRef = useRef(strokes);
  const sizeRef = useRef({ width: 0, height: 0, dpr: 1 });
  const paletteRef = useRef<{ ink: InkPalette; accent: string } | null>(null);
  const lastCommittedRef = useRef<CommittedSignature | null>(null);
  const frameRef = useRef(0);

  useEffect(() => {
    strokesRef.current = strokes;
  });

  const paintNow = useCallback(() => {
    const committedCtx = committedCanvasRef.current?.getContext("2d");
    const overlayCtx = overlayCanvasRef.current?.getContext("2d");
    const palette = paletteRef.current;
    const { width, height, dpr } = sizeRef.current;
    if (!committedCtx || !overlayCtx || !palette || width === 0) return;

    const live = liveRef.current;
    const view: ViewportInfo = { width, height, dpr, scrollY: live.scrollY };
    const currentStrokes = strokesRef.current;
    const selection: SelectionDraw | null =
      live.selectionIds.size > 0
        ? { ids: live.selectionIds, dx: live.moveDelta.x, dy: live.moveDelta.y }
        : null;

    const signature: CommittedSignature = {
      strokes: currentStrokes,
      hiddenIds: live.hiddenIds,
      selectionIds: live.selectionIds,
      moveDelta: live.moveDelta,
      scrollY: live.scrollY,
      width,
      height,
      dpr,
      palette: palette.ink,
    };
    if (!isSameSignature(lastCommittedRef.current, signature)) {
      drawCommittedLayer(committedCtx, {
        strokes: currentStrokes,
        hiddenIds: live.hiddenIds,
        selection,
        palette: palette.ink,
        view,
      });
      lastCommittedRef.current = signature;
    }

    drawOverlayLayer(overlayCtx, {
      liveStroke: live.liveStroke,
      eraserPath: live.eraserPath,
      eraserRadius: ERASER_RADIUS,
      lassoPath: live.lassoPath,
      selectionBounds: selectionBoundsFor(currentStrokes, selection),
      palette: palette.ink,
      accentColor: palette.accent,
      view,
    });
  }, []);

  const requestPaint = useCallback(() => {
    if (frameRef.current !== 0) return;
    frameRef.current = requestAnimationFrame(() => {
      frameRef.current = 0;
      paintNow();
    });
  }, [paintNow]);

  const scrollBy = useCallback(
    (deltaY: number) => {
      const live = liveRef.current;
      const maxScroll = Math.max(0, PAGE_HEIGHT - sizeRef.current.height);
      live.scrollY = Math.min(Math.max(live.scrollY + deltaY, 0), maxScroll);
      if (paperRef.current) paperRef.current.style.backgroundPositionY = `${-live.scrollY}px`;
      requestPaint();
    },
    [requestPaint],
  );

  // Resolve ink colors for the active theme (the theme attribute is already applied by now).
  useLayoutEffect(() => {
    const accent = getComputedStyle(document.documentElement).getPropertyValue("--accent").trim();
    paletteRef.current = { ink: readInkPalette(), accent };
    requestPaint();
  }, [theme, requestPaint]);

  // Keep both canvases matched to the paper's CSS size x devicePixelRatio.
  useLayoutEffect(() => {
    const paper = paperRef.current;
    if (!paper) return;

    const resize = () => {
      const dpr = window.devicePixelRatio || 1;
      const { width, height } = paper.getBoundingClientRect();
      sizeRef.current = { width, height, dpr };
      for (const canvas of [committedCanvasRef.current, overlayCanvasRef.current]) {
        if (!canvas) continue;
        canvas.width = Math.round(width * dpr);
        canvas.height = Math.round(height * dpr);
      }
      lastCommittedRef.current = null;
      scrollBy(0);
    };
    resize();
    const observer = new ResizeObserver(resize);
    observer.observe(paper);

    return () => observer.disconnect();
  }, [scrollBy]);

  // New stroke list (commit, undo, redo): drop transient gesture state and repaint.
  useLayoutEffect(() => {
    const live = liveRef.current;
    live.liveStroke = null;
    live.hiddenIds = new Set();
    live.moveDelta = { x: 0, y: 0 };

    if (live.selectionIds.size > 0) {
      const existing = new Set(strokes.map((stroke) => stroke.id));
      const kept = [...live.selectionIds].filter((id) => existing.has(id));
      if (kept.length !== live.selectionIds.size) {
        live.selectionIds = new Set(kept);
        onSelectionChange(kept);
      }
    }
    requestPaint();
  }, [strokes, onSelectionChange, requestPaint]);

  // Switching away from the lasso drops its selection.
  useLayoutEffect(() => {
    const live = liveRef.current;
    if (tool !== "lasso" && live.selectionIds.size > 0) {
      live.selectionIds = new Set();
      onSelectionChange([]);
      requestPaint();
    }
  }, [tool, onSelectionChange, requestPaint]);

  useEffect(() => () => cancelAnimationFrame(frameRef.current), []);

  const gestures = useCanvasGestures({
    canvasRef: overlayCanvasRef,
    liveRef,
    tool,
    color,
    getStrokes: () => strokesRef.current,
    onCommit,
    onSelectionChange,
    scrollBy,
    requestPaint,
  });

  const handleWheel = (event: WheelEvent<HTMLCanvasElement>) => scrollBy(event.deltaY);

  return (
    <div ref={paperRef} className={styles.paper}>
      <div className={styles.marginLine} aria-hidden="true" />
      <canvas ref={committedCanvasRef} className={styles.layer} aria-hidden="true" />
      <canvas
        ref={overlayCanvasRef}
        className={`${styles.layer} ${styles.overlay}`}
        role="img"
        aria-label="Notebook page. Write with a pen, finger or mouse."
        onWheel={handleWheel}
        onContextMenu={(event) => event.preventDefault()}
        {...gestures}
      />
      {children}
    </div>
  );
};
