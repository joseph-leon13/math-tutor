// Notebook toolbar: tools, ink colors, undo/redo, page navigation, "Check my work".
// Arrow keys move focus between controls (WAI-ARIA toolbar pattern); Tab still reaches all.
import type { KeyboardEvent, ReactNode } from "react";

import {
  CheckIcon,
  ChevronLeftIcon,
  ChevronRightIcon,
  EraserIcon,
  HighlighterIcon,
  LassoIcon,
  PenIcon,
  PlusIcon,
  RedoIcon,
  UndoIcon,
} from "../../icons/Icons.tsx";
import type { InkColorKey, Tool } from "../model/types.ts";
import styles from "./Toolbar.module.css";

interface ToolbarProps {
  penOnly: boolean;
  togglePenOnly: () => void;
  tool: Tool;
  onToolChange: (tool: Tool) => void;
  color: InkColorKey;
  onColorChange: (color: InkColorKey) => void;
  canUndo: boolean;
  canRedo: boolean;
  onUndo: () => void;
  onRedo: () => void;
  pageIndex: number;
  pageCount: number;
  onPreviousPage: () => void;
  onNextPage: () => void;
  onNewPage: () => void;
  onCheckWork: () => void;
}

const TOOLS: { tool: Tool; label: string; icon: ReactNode }[] = [
  { tool: "pen", label: "Pen", icon: <PenIcon /> },
  { tool: "highlighter", label: "Highlighter", icon: <HighlighterIcon /> },
  { tool: "eraser", label: "Eraser", icon: <EraserIcon /> },
  { tool: "lasso", label: "Lasso select", icon: <LassoIcon /> },
];

const COLORS: { key: InkColorKey; label: string; cssVar: string }[] = [
  { key: "ink", label: "Navy ink", cssVar: "var(--ink)" },
  { key: "text", label: "Black ink", cssVar: "var(--text)" },
  { key: "warn", label: "Orange ink", cssVar: "var(--warn)" },
];

const moveFocusWithArrows = (event: KeyboardEvent<HTMLDivElement>) => {
  if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") return;

  const controls = [...event.currentTarget.querySelectorAll<HTMLButtonElement>("button:enabled")];
  const index = controls.indexOf(document.activeElement as HTMLButtonElement);
  if (index === -1) return;

  event.preventDefault();
  const step = event.key === "ArrowRight" ? 1 : -1;
  controls[(index + step + controls.length) % controls.length]?.focus();
};

export const Toolbar = (props: ToolbarProps) => {
  const { tool, color, pageIndex, pageCount } = props;
  const pageNumber = pageIndex + 1;

  return (
    <div
      role="toolbar"
      aria-label="Pen tools"
      className={styles.toolbar}
      onKeyDown={moveFocusWithArrows}
    >
      {TOOLS.map((entry) => (
        <button
          key={entry.tool}
          type="button"
          className={styles.iconButton}
          aria-label={entry.label}
          aria-pressed={tool === entry.tool}
          onClick={() => props.onToolChange(entry.tool)}
        >
          {entry.icon}
        </button>
      ))}

      <div className={styles.divider} />

      {COLORS.map((entry) => (
        <button
          key={entry.key}
          type="button"
          className={styles.swatchButton}
          aria-label={entry.label}
          aria-pressed={color === entry.key}
          onClick={() => props.onColorChange(entry.key)}
        >
          <span
            className={styles.swatch}
            style={{ background: entry.cssVar, color: entry.cssVar }}
          />
        </button>
      ))}

      <div className={styles.divider} />

      <button
        type="button"
        className={styles.iconButton}
        aria-label="Undo"
        disabled={!props.canUndo}
        onClick={props.onUndo}
      >
        <UndoIcon />
      </button>
      <button
        type="button"
        className={styles.iconButton}
        aria-label="Redo"
        disabled={!props.canRedo}
        onClick={props.onRedo}
      >
        <RedoIcon />
      </button>

      <button
        type="button"
        className={styles.touch}
        aria-pressed={props.penOnly}
        onClick={props.togglePenOnly}
        title="Ignore finger drawing and keep two-finger scrolling"
      >
        Pen only
      </button>
      <div className={styles.spacer} />

      <div className={styles.pageNav} role="group" aria-label="Pages">
        <button
          type="button"
          className={styles.iconButton}
          aria-label="Previous page"
          disabled={pageIndex === 0}
          onClick={props.onPreviousPage}
        >
          <ChevronLeftIcon />
        </button>
        <span className={styles.pageLabel} aria-live="polite">
          <span className={styles.pageLong}>
            Page {pageNumber} of {pageCount}
          </span>
          <span className={styles.pageShort}>
            p. {pageNumber}/{pageCount}
          </span>
        </span>
        <button
          type="button"
          className={styles.iconButton}
          aria-label="Next page"
          disabled={pageIndex >= pageCount - 1}
          onClick={props.onNextPage}
        >
          <ChevronRightIcon />
        </button>
        <button
          type="button"
          className={styles.iconButton}
          aria-label="New page"
          onClick={props.onNewPage}
        >
          <PlusIcon />
        </button>
      </div>

      <button type="button" className={styles.primaryButton} onClick={props.onCheckWork}>
        <CheckIcon size={18} strokeWidth={2.5} />
        <span className={styles.checkLong}>Check my work</span>
        <span className={styles.checkShort}>Check</span>
      </button>
    </div>
  );
};
