// Right-hand notebook column: toolbar + ink canvas, keyboard shortcuts, selection actions.
import { useCallback, useEffect, useState } from "react";

import { TrashIcon } from "../../icons/Icons.tsx";
import { useNotebook } from "../hooks/useNotebook.ts";
import type { InkColorKey, Tool } from "../model/types.ts";
import { exportStrokesPng } from "../render/exportCrop.ts";
import { readInkPalette } from "../render/inkPalette.ts";
import { NotebookCanvas } from "./NotebookCanvas.tsx";
import styles from "./NotebookView.module.css";
import { Toolbar } from "./Toolbar.tsx";

interface NotebookViewProps {
  theme: string;
}

const isTypingTarget = (target: EventTarget | null): boolean =>
  target instanceof HTMLElement &&
  (target.tagName === "INPUT" || target.tagName === "TEXTAREA" || target.isContentEditable);

export const NotebookView = ({ theme }: NotebookViewProps) => {
  const notebook = useNotebook();
  const { page, commit, undo, redo } = notebook;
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

  const handleCheckWork = () => {
    console.info("[notebook] Check my work: not wired yet (Phase 3)");
  };

  return (
    <section aria-label="Notebook" className={styles.notebook}>
      <Toolbar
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
        onCheckWork={handleCheckWork}
      />

      {notebook.isLoaded && page ? (
        <NotebookCanvas
          key={page.id}
          strokes={page.strokes}
          tool={tool}
          color={color}
          theme={theme}
          onCommit={commit}
          onSelectionChange={setSelectedIds}
        >
          {selectedIds.length > 0 && (
            <button type="button" className={styles.deleteButton} onClick={deleteSelection}>
              <TrashIcon size={18} />
              Delete {selectedIds.length === 1 ? "stroke" : `${selectedIds.length} strokes`}
            </button>
          )}
          {notebook.isInkUnsaved && (
            <div role="alert" className={styles.saveWarning}>
              Ink is not being saved on this device. Keep this tab open.
            </div>
          )}
        </NotebookCanvas>
      ) : (
        <div className={styles.loadingPaper} aria-busy="true" />
      )}
    </section>
  );
};
