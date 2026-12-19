// Right-hand notebook column: toolbar + ink canvas, keyboard shortcuts, selection actions.
import { useLayoutEffect, useContext, useCallback, useEffect, useState } from "react";

import { StudyContext } from "../../study/session.ts";
import { useAnnotations } from "../../ink/annotations.ts";
import { Marks } from "../../ink/Marks.tsx";
import { InkBar, type LabInk } from "../../ink/InkBar.tsx";
import { TrashIcon } from "../../icons/Icons.tsx";
import { useNotebook } from "../hooks/useNotebook.ts";
import type { InkColorKey, Tool } from "../model/types.ts";
import { exportStrokesPng } from "../render/exportCrop.ts";
import { readInkPalette } from "../render/inkPalette.ts";
import { NotebookCanvas } from "./NotebookCanvas.tsx";
import styles from "./NotebookView.module.css";
import { Toolbar } from "./Toolbar.tsx";

interface NotebookViewProps {
  onReady?: (id: string | null) => void;
  lab?: LabInk;
  onPending: (pending: boolean) => void;
  theme: string;
  ocrHost: string | null;
}

const isTypingTarget = (target: EventTarget | null): boolean =>
  target instanceof HTMLElement &&
  (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.isContentEditable);

export const NotebookView = ({ theme, ocrHost, onPending, lab, onReady }: NotebookViewProps) => {
  const study = useContext(StudyContext);
  const notebook = useNotebook(lab?.id ?? study?.session.id);
  const { page, commit, undo, redo } = notebook;
  const owned = study?.session.id;
  useLayoutEffect(() => {
    if (owned && notebook.isLoaded && !notebook.locked && !notebook.storageUnavailable)
      onReady?.(owned);
    return () => onReady?.(null);
  }, [owned, notebook.isLoaded, notebook.locked, notebook.storageUnavailable, onReady]);
  const pending = notebook.isLoaded && !notebook.storageUnavailable && !notebook.isSaved;
  useLayoutEffect(() => {
    onPending(pending);
    return () => onPending(false);
  }, [pending, onPending]);
  useEffect(() => {
    if (!pending) return;
    const protect = (e: BeforeUnloadEvent) => {
      e.preventDefault();
      e.returnValue = true;
    };
    window.addEventListener("beforeunload", protect);
    return () => window.removeEventListener("beforeunload", protect);
  }, [pending]);
  const [penOnly, setPenOnly] = useState(() => localStorage.getItem("pen-only") === "on");
  const [tool, setTool] = useState<Tool>("pen");
  const [color, setColor] = useState<InkColorKey>("ink");
  const [selectedIds, setSelectedIds] = useState<string[]>([]);

  const deleteSelection = useCallback(() => {
    if (!page || selectedIds.length === 0) return;

    const selected = new Set(selectedIds);
    const removed = page.strokes
      .map((stroke, index) => ({ stroke, index }))
      .filter((entry) => selected.has(entry.stroke.id));
    if (removed.length > 0) commit({ type: "remove", removed });
  }, [page, selectedIds, commit]);

  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if (isTypingTarget(event.target)) return;

      const isModifier = event.ctrlKey || event.metaKey;
      const key = event.key.toLowerCase();
      if (isModifier && key === "z") {
        event.preventDefault();
        if (event.shiftKey) redo();
        else undo();
      } else if (isModifier && key === "y") {
        event.preventDefault();
        redo();
      } else if ((event.key === "Delete" || event.key === "Backspace") && selectedIds.length > 0) {
        event.preventDefault();
        deleteSelection();
      }
    };
    window.addEventListener("keydown", handleKeyDown);

    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [undo, redo, deleteSelection, selectedIds.length]);

  // Debug hook for Phase 3 (/ink crop export); dev builds only.
  useEffect(() => {
    if (!import.meta.env.DEV || !page) return;

    const debugWindow = window as unknown as { notebookDebug?: unknown };
    debugWindow.notebookDebug = {
      exportCurrentPagePng: () => exportStrokesPng(page.strokes),
      palette: readInkPalette,
    };
  }, [page]);

  const { marks, addMark } = useAnnotations(lab?.id ?? study?.session.id);
  const [check, setCheck] = useState(0);
  if (!navigator.locks)
    return (
      <section role="alert" className={styles.notebook}>
        This browser cannot protect the notebook from another editor. Open Notebook Tutor on
        localhost or HTTPS using the same profile as your saved pages.
      </section>
    );
  if (notebook.locked)
    return (
      <section role="alert" className={styles.notebook}>
        This notebook is open in another tab. Close it there to write here.
        <button onClick={study ? () => location.reload() : notebook.reopen}>
          Retry opening notebook
        </button>
      </section>
    );
  if (notebook.storageUnavailable)
    return (
      <section role="alert" className={styles.notebook}>
        Could not open the saved notebook. Your existing pages have not been replaced.
        <button onClick={study ? () => location.reload() : notebook.reopen}>
          Retry opening notebook
        </button>
      </section>
    );
  return (
    <section aria-label="Notebook" className={styles.notebook}>
      <Toolbar
        penOnly={penOnly}
        togglePenOnly={() => {
          setPenOnly(!penOnly);
          localStorage.setItem("pen-only", penOnly ? "off" : "on");
        }}
        tool={tool}
        onToolChange={setTool}
        color={color}
        onColorChange={setColor}
        canUndo={notebook.canUndo}
        canRedo={notebook.canRedo}
        onUndo={undo}
        onRedo={redo}
        pageIndex={notebook.pageIndex}
        pageCount={notebook.pageCount}
        onPreviousPage={() => notebook.goToPage(notebook.pageIndex - 1)}
        onNextPage={() => notebook.goToPage(notebook.pageIndex + 1)}
        onNewPage={notebook.newPage}
        onCheckWork={() => setCheck((n) => n + 1)}
      />

      {notebook.isLoaded && page ? (
        <NotebookCanvas
          penOnly={penOnly}
          key={page.id}
          strokes={page.strokes}
          tool={tool}
          color={color}
          theme={theme}
          onCommit={commit}
          onSelectionChange={setSelectedIds}
        >
          <Marks whole={!!lab} strokes={page.strokes} marks={marks} />
          {selectedIds.length > 0 && (
            <button type="button" className={styles.deleteButton} onClick={deleteSelection}>
              <TrashIcon size={18} />
              Delete {selectedIds.length === 1 ? "stroke" : `${selectedIds.length} strokes`}
            </button>
          )}
          {notebook.isInkUnsaved && (
            <div role="alert" className={styles.saveWarning}>
              Ink is not being saved on this device. Keep this tab open.{" "}
              <button onClick={notebook.retry}>Retry save</button>
            </div>
          )}
        </NotebookCanvas>
      ) : (
        <div className={styles.loadingPaper} aria-busy="true" />
      )}
      {notebook.isLoaded && page && (
        <InkBar
          key={`reading-${page.id}`}
          page={page}
          saved={notebook.isSaved}
          lab={lab}
          host={lab ? "manual" : ocrHost}
          check={check}
          onMark={addMark}
        />
      )}
    </section>
  );
};
