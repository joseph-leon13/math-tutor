import { courseFor } from "../study/courses";
import { useEffect, useContext, useRef, useState } from "react";
import { ChevronDownIcon, ChevronUpIcon } from "../icons/Icons.tsx";
import {
  api,
  assessment,
  failure,
  percent,
  type Phase,
  type Session,
  type Step,
} from "../study/api.ts";
import { StudyContext } from "../study/session.ts";
import { scratchProblem } from "../ink/client.ts";
import { CodeCell } from "../study/CodeCell.tsx";
import { Rubric } from "../study/Rubric.tsx";
import { Math as Formula } from "./MathText.tsx";
import styles from "./TutorPanel.module.css";
import ui from "../study/Study.module.css";

export type Voice = "Guide" | "Quiz" | "Explain";
const modes: Voice[] = ["Guide", "Quiz", "Explain"];
interface Props {
  prerequisite?: string;
  returning: boolean;
  isPortrait: boolean;
  voice: Voice;
  setVoice: (voice: Voice) => void;
  ask: (question: string) => void;
  feedback: string;
  busy: boolean;
  update: (session: Session) => void;
  next: (skill?: string) => void;
}

function StepCard({ step, index, solve }: { step: Step; index: number; solve: boolean }) {
  const counter = step.counterexample;
  return (
    <article className={ui.step} data-verdict={step.verdict}>
      <small>
        Step {index + 1} · {step.verdict}
        {step.pending_derivative ? " · derivative pending" : ""}
      </small>
      <div className={ui.formula}>
        <Formula tex={step.latex} />
      </div>
      <div>{step.detail}</div>
      {counter && (
        <div className={ui.numeric}>
          <strong>
            At{" "}
            {Object.entries(counter.point)
              .map(([name, value]) => name + " = " + Number(value.toPrecision(5)))
              .join(", ")}
          </strong>
          <span>
            {solve ? "Your equation residual" : "Your expression"}{" "}
            {Number(counter.got.toPrecision(6))}
          </span>
          <span>
            {solve ? "Original equation residual" : "Reference"}{" "}
            {Number(counter.expected.toPrecision(6))}
          </span>
          {counter.finite_difference != null && (
            <span>Finite difference {Number(counter.finite_difference.toPrecision(6))}</span>
          )}
        </div>
      )}
    </article>
  );
}
const Feedback = ({ text }: { text: string }) => (
  <div className={ui.notice} role="status">
    {text
      .split(/(\\\([\s\S]*?\\\)|\$[^$]+\$)/g)
      .map((part, i) =>
        i % 2 ? (
          <Formula key={i} tex={part.startsWith("$") ? part.slice(1, -1) : part.slice(2, -2)} />
        ) : (
          part
        ),
      )}
  </div>
);

export function TutorPanel({
  prerequisite,
  returning,
  isPortrait,
  voice,
  setVoice,
  ask,
  feedback,
  busy,
  update,
  next,
}: Props) {
  const active = useContext(StudyContext);
  const session = active?.session;
  const [open, setOpen] = useState(true);
  const [question, setQuestion] = useState("");
  const [latex, setLatex] = useState("");
  const [phase, setPhase] = useState<Phase | "ink">("ink");
  const [issue, setIssue] = useState("");
  const [challenge, setChallenge] = useState("");
  const [working, setWorking] = useState(false);
  const body = useRef<HTMLDivElement>(null);
  const restricted = session && assessment(session);
  const phases: Partial<Record<Phase | "ink", string>> = restricted
    ? session.mode === "exam"
      ? { ink: "Derive", code: "Experiment" }
      : { ink: "Placement" }
    : {
        claim: "Claim",
        ink: "Derive",
        code: "Experiment",
        defense1: "Defense 1",
        defense2: "Defense 2",
      };
  const endpoint = "sessions/" + session?.id;
  const save = async (covered: boolean[], answer: string) => {
    if (!session || phase === "ink") return;
    const { score } = await api<{ score: number }>(endpoint + "/phases", {
      phase,
      covered,
      answer,
    });
    update({ ...session, phases: { ...session.phases, [phase]: score } });
  };
  const hint = async () => {
    if (!session) return;
    setWorking(true);
    setIssue("");
    try {
      const reply = await api<{ hint_level: number; hint: string }>(endpoint + "/hints", {});
      update({ ...session, hint_level: reply.hint_level, hints: [...session.hints, reply.hint] });
    } catch (error) {
      setIssue(failure(error));
    } finally {
      setWorking(false);
    }
  };
  const requestChallenge = async () => {
    setWorking(true);
    try {
      setChallenge((await api<{ message: string }>(endpoint + "/challenges", {})).message);
    } catch (error) {
      setIssue(failure(error));
    } finally {
      setWorking(false);
    }
  };
  const typed = async () => {
    if (!active) return;
    setWorking(true);
    setIssue("");
    try {
      await active.submit(latex);
      setLatex("");
    } catch (error) {
      setIssue(failure(error));
    } finally {
      setWorking(false);
    }
  };
  const numerical = Boolean(courseFor(session?.skill_id));
  const prompt = session?.prompt ?? "Differentiate with respect to x.";
  const problem = session?.problem ?? scratchProblem;
  const last = session?.steps.at(-1);
  const attempted = session?.steps.some((step) => step.is_final || step.verdict === "incorrect");
  useEffect(() => {
    if (feedback && phase === "ink") body.current?.scrollTo({ top: body.current.scrollHeight });
  }, [feedback, phase]);
  const phaseQuestion =
    phase === "claim"
      ? session?.claim
      : phase === "defense1"
        ? session?.defense[0]
        : phase === "defense2"
          ? session?.defense[1]
          : undefined;
  const remedial = returning || last?.is_final ? null : session?.remediation_id;
  return (
    <section aria-label="Tutor" className={isPortrait ? styles.drawer : styles.panel}>
      <div className={styles.header}>
        <div className={styles.identity}>
          <span className={styles.avatar}>T</span>
          <div className={styles.identityText}>
            <strong>{restricted ? "Assessment" : session ? "Tutor" : "Scratch notebook"}</strong>
            <span className={styles.tagline}>
              {session
                ? session.mode + " · Level " + session.difficulty
                : "Practice without mastery credit"}
            </span>
          </div>
        </div>
        {session && !restricted && (
          <div className={styles.segmented}>
            {modes.map((mode) => (
              <button
                key={mode}
                className={styles.segment}
                aria-pressed={voice === mode}
                onClick={() => setVoice(mode)}
              >
                {mode}
              </button>
            ))}
          </div>
        )}
        {isPortrait && (
          <button
            className={styles.collapseButton}
            aria-label={open ? "Collapse tutor" : "Expand tutor"}
            onClick={() => setOpen(!open)}
          >
            {open ? <ChevronUpIcon /> : <ChevronDownIcon />}
          </button>
        )}
      </div>
      {isPortrait && !open && (
        <div className={styles.pinned}>
          {numerical ? (
            <span>{prompt}</span>
          ) : (
            <Formula
              tex={
                problem.kind === "differentiate" ? "f(x)=" + problem.expression : problem.expression
              }
            />
          )}{" "}
          {last && <span>{last.verdict}</span>}
        </div>
      )}
      {(!isPortrait || open) && (
        <div className={styles.panelBody} ref={body}>
          {session && !restricted && (
            <details
              className={ui.card}
              open={phase === "claim" || (numerical && phase === "ink" && !last)}
            >
              <summary>{session.title}</summary>
              <p>{session.concept}</p>
              <p>Example · {session.example}</p>
            </details>
          )}
          {session && (
            <div className={ui.row}>
              {Object.entries(phases).map(([name, label]) => (
                <button
                  key={name}
                  aria-pressed={phase === name}
                  className={ui.tab}
                  onClick={() => {
                    setIssue("");
                    setPhase(name as Phase | "ink");
                  }}
                >
                  {label}
                  {name !== "ink" && session.phases[name as Phase] !== undefined
                    ? " · " + percent(session.phases[name as Phase]!)
                    : ""}
                </button>
              ))}
            </div>
          )}
          {phase === "ink" && (
            <>
              <section className={ui.problem}>
                <small>{session?.title ?? "Product + chain rule"}</small>
                <p>{prompt}</p>
                {!numerical && (
                  <div className={ui.formula}>
                    <Formula
                      tex={
                        problem.kind === "differentiate"
                          ? "f(x)=" + problem.expression
                          : problem.expression
                      }
                    />
                  </div>
                )}{" "}
                {session && !restricted && (
                  <>
                    <div className={ui.row}>
                      <button disabled={working || session.hint_level >= 3} onClick={hint}>
                        {
                          [
                            "Hint · 1 of 3",
                            "Show rule · 2 of 3",
                            "Reveal solution · 3 of 3",
                            "All hints used",
                          ][session.hint_level]
                        }
                      </button>
                      {!returning && (
                        <button disabled={working} onClick={() => next()}>
                          Skip
                        </button>
                      )}
                    </div>
                    {session.hints.slice(0, session.hint_level).map((h, i) => (
                      <div key={i}>{i === 2 ? <Formula tex={h} /> : h}</div>
                    ))}
                  </>
                )}
              </section>
              {!session && (
                <section className={ui.card}>
                  <h2>Write a line</h2>
                  <p>
                    Check the reading below the page, fix any missing marks, then confirm it. End
                    this session to choose a guided drill. Your scratch pages stay on this device.
                  </p>
                </section>
              )}
              {session && (
                <>
                  {session.mode !== "exam" && (
                    <form
                      className={ui.row}
                      onSubmit={(e) => {
                        e.preventDefault();
                        void typed();
                      }}
                    >
                      <input
                        className={ui.grow}
                        aria-label="Typed LaTeX"
                        placeholder={numerical ? "x = … (exact value)" : "Or type a step in LaTeX"}
                        maxLength={500}
                        disabled={working}
                        value={latex}
                        onChange={(e) => setLatex(e.target.value)}
                      />
                      <button disabled={!latex.trim() || working}>Check step</button>
                    </form>
                  )}
                  {last?.verdict === "correct" && !last.is_final && (
                    <p className={ui.notice}>
                      Valid intermediate step.{" "}
                      {problem.kind === "solve"
                        ? "Isolate the variable to finish."
                        : problem.kind === "integrate"
                          ? "Give the antiderivative."
                          : "Write the requested derivative in evaluated form."}
                    </p>
                  )}
                  {last && (
                    <StepCard
                      solve={problem.kind === "solve"}
                      step={last}
                      index={session.steps.length - 1}
                    />
                  )}
                  {session.steps.length > 1 && (
                    <details className={ui.card}>
                      <summary>Earlier steps · {session.steps.length - 1}</summary>
                      {session.steps.slice(0, -1).map((step, i) => (
                        <StepCard solve={problem.kind === "solve"} key={i} step={step} index={i} />
                      ))}
                    </details>
                  )}
                </>
              )}
            </>
          )}
          {session && phaseQuestion && (
            <Rubric
              key={phase}
              id={session.id}
              phase={phase}
              question={phaseQuestion}
              save={save}
            />
          )}
          {phase === "code" && session && (
            <CodeCell
              storageKey={"cell-" + session.id}
              cell={session.code}
              onRun={(passed, source) => save([passed], source)}
            />
          )}
          {phase === "code" && !restricted && session?.phases.code !== undefined && (
            <>
              <button disabled={working} onClick={requestChallenge} className={ui.tab}>
                Challenge my experiment
              </button>
              {challenge && <Feedback text={challenge} />}
            </>
          )}
          {issue && <div role="alert">{issue}</div>}
          {session && !restricted && phase === "ink" && (
            <>
              {busy ? (
                <div role="status">Tutor is thinking…</div>
              ) : (
                feedback && <Feedback text={feedback} />
              )}
              {remedial && (
                <button
                  className={ui.tab}
                  onClick={() => {
                    next(remedial);
                  }}
                >
                  Review {prerequisite ?? "prerequisite"} and return
                </button>
              )}
            </>
          )}
          {session?.mode === "placement" && !attempted ? (
            <p>Submit a final answer to continue placement.</p>
          ) : session?.mode === "exam" && (!attempted || session.phases.code === undefined) ? (
            <p>Submit your handwritten answer and run the experiment to continue.</p>
          ) : (
            session && (
              <button className={ui.primary} disabled={working} onClick={() => next()}>
                {returning
                  ? "Return to original problem"
                  : last?.is_final
                    ? "Continue"
                    : "Next problem"}
              </button>
            )
          )}
        </div>
      )}
      {session && !restricted && (!isPortrait || open) && (
        <form
          className={ui.ask}
          onSubmit={(e) => {
            e.preventDefault();
            setPhase("ink");
            ask(question);
            setQuestion("");
            setTimeout(() => body.current?.scrollTo({ top: body.current.scrollHeight }), 50);
          }}
        >
          <input
            placeholder="Ask about your reasoning…"
            aria-label="Ask the tutor"
            maxLength={1000}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
          />
          <button disabled={busy || !question.trim()}>Ask</button>
        </form>
      )}
    </section>
  );
}
