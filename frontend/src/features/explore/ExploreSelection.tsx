import { Explanation, MathProse } from "./MathProse";
import { lazy, Suspense, useEffect, useRef, useState } from "react";
import { api, failure } from "../study/api";
import { Math as Formula } from "../tutor/MathText";
import { selectedPassage, formulaPassage, type Passage } from "./selection";
import css from "./ExploreSelection.module.css";

const References = lazy(() => import("./References"));
type Turn = { question: string; message: string };
const prompts: [string, string][] = [
  ["Explain simply", "Explain this in plain English. Define the jargon and give the intuition."],
  [
    "Step by step",
    "Expand every skipped step. Explain where each number or symbol comes from and why the step works.",
  ],
  [
    "Show an example",
    "Walk me through a concrete example with small numbers, then show how to check it.",
  ],
  ["Go deeper", "Explore why this works, the assumptions it needs, and when it can fail."],
];
function Question({ text }: { text: string }) {
  const shortcut = prompts.find(([, q]) => q === text);
  return (
    <strong className={css.question}>
      <MathProse text={shortcut?.[0] ?? text} />
    </strong>
  );
}

function Discussion({
  passage,
  sessionId,
  close,
}: {
  passage: Passage;
  sessionId?: string;
  close: () => void;
}) {
  const { selection, topic, context, rect, formula } = passage;
  const [question, setQuestion] = useState("");
  const [turns, setTurns] = useState<Turn[]>([]);
  const [pending, setPending] = useState("");
  const [error, setError] = useState("");
  const [research, toggle] = useState(false);
  const controller = useRef<AbortController | null>(null);
  const viewport = useRef<HTMLDivElement>(null);
  const latest = useRef<HTMLDivElement>(null);
  const long = selection.length > 1800;
  useEffect(() => () => controller.current?.abort(), []);
  useEffect(() => {
    if (latest.current && viewport.current) viewport.current.scrollTop = latest.current.offsetTop;
  }, [pending, turns, research, error]);
  function cancel() {
    controller.current?.abort();
    controller.current = null;
    setQuestion((q) => q || pending);
    setPending("");
  }
  async function ask(q: string) {
    const request = q.trim();
    if (!request || long || controller.current) return;
    const task = new AbortController();
    controller.current = task;
    if (q === question) setQuestion("");
    setPending(request);
    setError("");
    toggle(false);
    try {
      const { message } = await api<{ message: string }>(
        "explanations",
        {
          selection,
          topic,
          context,
          question: request,
          session_id: sessionId,
          history: turns.slice(-4),
        },
        task.signal,
      );
      if (task.signal.aborted) return;
      setTurns((t) => [...t, { question: request, message }]);
    } catch (e) {
      if (!task.signal.aborted) {
        setError(failure(e));
        setQuestion(request);
      }
    } finally {
      if (controller.current === task) {
        controller.current = null;
        setPending("");
      }
    }
  }
  const [flipped, flip] = useState(false);
  const preferLeft = rect.left >= 450 || rect.left > innerWidth - rect.right;
  const side = preferLeft !== flipped ? "left" : "right";
  return (
    <aside
      data-explore=""
      className={css.panel}
      data-side={side}
      data-position={rect.top > innerHeight / 2 !== flipped ? "top" : "bottom"}
      aria-label="Explore selection"
    >
      <header>
        <div>
          <small>Explore selection</small>
          <strong>{topic}</strong>
        </div>
        <button aria-label="Move panel" title="Move panel" onClick={() => flip(!flipped)}>
          ⇄
        </button>
        <button aria-label="Close exploration" onClick={close}>
          ×
        </button>
      </header>
      <blockquote>
        {long ? (
          selection.slice(0, 240) + "…"
        ) : formula ? (
          <Formula tex={selection} />
        ) : (
          <MathProse text={selection} />
        )}
      </blockquote>
      {long && <p role="alert">Select a shorter passage, up to 1,800 characters.</p>}
      <div className={css.actions}>
        {turns.length || pending ? (
          <select
            aria-label="Ask another way"
            value=""
            disabled={!!pending}
            onChange={(e) => void ask(e.target.value)}
          >
            <option value="" disabled>
              Ask another way…
            </option>
            {prompts.map(([name, q]) => (
              <option key={name} value={q}>
                {name}
              </option>
            ))}
          </select>
        ) : (
          prompts.map(([name, q]) => (
            <button key={name} disabled={!!pending || long} onClick={() => void ask(q)}>
              {name}
            </button>
          ))
        )}
        <button aria-pressed={research} onClick={() => toggle(!research)}>
          {research ? "Back to tutor" : "Search guides"}
        </button>
      </div>
      <div ref={viewport} className={css.scroll}>
        {research ? (
          <Suspense fallback={<p>Opening local guides…</p>}>
            <References initial={selection.slice(0, 125)} />
          </Suspense>
        ) : (
          <>
            {turns.map(({ question, message }, i) => (
              <div ref={i === turns.length - 1 && !pending && !error ? latest : null} key={i}>
                <Question text={question} />
                <Explanation text={message} />
              </div>
            ))}
            {pending && (
              <div ref={latest} role="status">
                <Question text={pending} />
                <p>Asking the local tutor…</p>
              </div>
            )}
            {error && (
              <div ref={latest} role="alert">
                {error} Try again or search the local guides.
              </div>
            )}
          </>
        )}
      </div>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void ask(question);
        }}
      >
        <textarea
          aria-label="Ask about selection"
          rows={2}
          maxLength={1000}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          disabled={!!pending || long}
          placeholder={turns.length ? "Ask a follow-up…" : "What would you like to understand?"}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
              e.preventDefault();
              void ask(question);
            }
          }}
        />
        <footer>
          <small>Local tutor · No grading</small>
          {pending ? (
            <button type="button" onClick={cancel}>
              Stop
            </button>
          ) : (
            <button type="submit" disabled={!question.trim() || long}>
              Ask →
            </button>
          )}
        </footer>
      </form>
    </aside>
  );
}
export function ExploreSelection({ sessionId }: { sessionId?: string }) {
  const [source, set] = useState<{ passage: Passage; id: number }>();
  const serial = useRef(0);
  function close() {
    set(undefined);
  }
  useEffect(() => {
    let timer: number | undefined;
    function present(passage: Passage | null) {
      if (!passage) return;
      const id = ++serial.current;
      set((prev) =>
        prev?.passage.anchor === passage.anchor && prev.passage.selection === passage.selection
          ? prev
          : { passage, id },
      );
    }
    function changed(event: Event) {
      if (event.target instanceof Element && event.target.closest("[data-explore]")) return;
      clearTimeout(timer);
      timer = window.setTimeout(() => present(selectedPassage()), 210);
    }
    function click(e: MouseEvent) {
      if (!(e.target instanceof Element) || e.target.closest("[data-explore]")) return;
      if (!window.getSelection()?.isCollapsed) return;
      clearTimeout(timer);
      const formula = formulaPassage(e.target);
      if (formula) present(formula);
      else close();
    }
    function key(e: KeyboardEvent) {
      if (e.key === "Escape") {
        clearTimeout(timer);
        close();
      }
    }
    document.addEventListener("selectionchange", changed);
    document.addEventListener("click", click);
    document.addEventListener("keydown", key);
    return () => {
      clearTimeout(timer);
      document.removeEventListener("selectionchange", changed);
      document.removeEventListener("click", click);
      document.removeEventListener("keydown", key);
    };
  }, []);
  useEffect(() => {
    if (!source) return;
    const observer = new MutationObserver(() => {
      if (!source.passage.anchor.isConnected) close();
    });
    observer.observe(document.body, { subtree: true, childList: true });
    return () => observer.disconnect();
  }, [source]);
  return source ? (
    <Discussion key={source.id} passage={source.passage} sessionId={sessionId} close={close} />
  ) : null;
}
