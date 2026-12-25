import { ExploreSelection } from "./features/explore/ExploreSelection";
import { courseFor, linkedCourse } from "./features/study/courses";
import { linkedGuide } from "./features/guides/links";
import { useEffect, useState, useRef } from "react";
import { ComputeSettings } from "./features/compute/ComputeSettings.tsx";
import { getCadence } from "./features/compute/preferences.ts";
import { useHealth } from "./features/health/useHealth.ts";
import { usePortraitOrientation } from "./features/layout/useMediaQuery.ts";
import { NotebookView } from "./features/notebook/components/NotebookView.tsx";
import { Header } from "./features/shell/Header.tsx";
import { useTheme } from "./features/theme/useTheme.ts";
import { TutorPanel, type Voice } from "./features/tutor/TutorPanel.tsx";
import {
  api,
  assessment,
  failure,
  type Assignment,
  type Session,
  type Step,
  type Study,
} from "./features/study/api.ts";
import { nextDrill } from "./features/study/plan.ts";
import { StudyContext } from "./features/study/session.ts";
import { Dashboard, tabs } from "./features/study/Dashboard.tsx";
import ui from "./features/study/Study.module.css";
import styles from "./App.module.css";

type Route = { kind: "board" } | { kind: "scratch" } | { kind: "session"; session: Session };
const initialRoute = (): Route =>
  location.hash === "#scratch" ? { kind: "scratch" } : { kind: "board" };

export function App() {
  const { theme, toggleTheme } = useTheme();
  const health = useHealth();
  const isPortrait = usePortraitOrientation();
  const [settings, setSettings] = useState(false);
  const [route, setRoute] = useState<Route>(initialRoute);
  const [board, setBoard] = useState<Study>();
  const [tab, setTab] = useState(
    () =>
      linkedCourse(new URL(location.href))?.tab ??
      (linkedGuide(new URL(location.href)) ? "Guides" : "Home"),
  );
  const [issue, setIssue] = useState("");
  const [start, setStart] = useState(Date.now);
  const [loading, setLoading] = useState(false);
  const [voice, setVoice] = useState<Voice>("Guide");
  const [feedback, setFeedback] = useState("");
  const [busy, setBusy] = useState(false);
  const tutorRequest = useRef<AbortController | null>(null);
  const grading = useRef(false);
  const [editor, setEditor] = useState<string | null>(null);
  const [inkPending, setInkPending] = useState(false);
  const restoring = useRef<AbortController | null>(null);
  const drill = useRef<Assignment[]>([]);
  const queue = useRef<Assignment[]>([]);
  const [backTo, setBackTo] = useState<string | null>(null);
  const session = route.kind === "session" ? route.session : null;
  // Keep the plan on this history entry. Opening a notebook from the archive
  // intentionally starts a new timer, while reloading continues the current one.
  useEffect(() => {
    if (!session) return;
    history.replaceState(
      {
        id: session.id,
        start,
        voice,
        drill: drill.current,
        queue: queue.current,
        backTo,
      },
      "",
    );
  }, [session, start, voice, backTo]);
  const refresh = async () => {
    const snapshot = await api<Study>("study");
    setBoard(snapshot);
    return snapshot;
  };
  useEffect(() => {
    const controller = new AbortController();
    restoring.current = controller;
    const id = location.hash.match(/^#session-([0-9a-f-]{36})$/)?.[1];
    if (id)
      api<Session>("sessions/" + id, undefined, controller.signal)
        .then((session) => {
          if (controller.signal.aborted) return;
          const saved = history.state;
          if (
            saved?.id === session.id &&
            Number.isFinite(saved.start) &&
            Array.isArray(saved.drill) &&
            Array.isArray(saved.queue)
          ) {
            setStart(saved.start);
            setVoice(saved.voice === "Explain" || saved.voice === "Quiz" ? saved.voice : "Guide");
            drill.current = saved.drill;
            queue.current = saved.queue;
            setBackTo(saved.backTo);
          }
          setRoute({ kind: "session", session });
        })
        .catch((error) => {
          if (!controller.signal.aborted) setIssue(failure(error));
        });
    const dashboardRequest = new AbortController();
    api<Study>("study", undefined, dashboardRequest.signal)
      .then((snapshot) => {
        if (!dashboardRequest.signal.aborted) setBoard(snapshot);
      })
      .catch((error) => {
        if (!dashboardRequest.signal.aborted) setIssue(failure(error));
      });
    return () => {
      controller.abort();
      dashboardRequest.abort();
    };
  }, []);
  const enter = (target: Route) => {
    tutorRequest.current?.abort();
    setBusy(false);
    setFeedback("");
    setRoute(target);
    history.replaceState(
      null,
      "",
      target.kind === "board"
        ? location.pathname
        : target.kind === "scratch"
          ? "#scratch"
          : "#session-" + target.session.id,
    );
  };
  const transition = async (action: () => Promise<void>) => {
    if (loading || grading.current) return;
    if (inkPending) {
      setIssue("Waiting for your ink to save. Keep this session open.");
      return;
    }
    restoring.current?.abort();
    setLoading(true);
    setIssue("");
    try {
      await action();
    } catch (error) {
      setIssue(failure(error));
    } finally {
      setLoading(false);
    }
  };
  function resume(id: string) {
    void transition(async () => {
      drill.current = [];
      queue.current = [];
      setBackTo(null);
      setStart(Date.now());
      enter(
        id === "scratch"
          ? { kind: "scratch" }
          : { kind: "session", session: await api<Session>("sessions/" + id) },
      );
    });
  }
  const assign = async (assignment: Assignment) => {
    const current = await api<Session>("sessions", assignment);
    enter({ kind: "session", session: current });
  };
  function begin(plan: Assignment[], timed = false) {
    const first = plan[0];
    if (!first) return;
    void transition(async () => {
      drill.current = timed ? plan : [];
      queue.current = timed ? [] : plan.slice(1);
      setBackTo(null);
      const mode = sessionStorage.getItem("voice");
      setVoice(mode === "Quiz" || mode === "Explain" ? mode : "Guide");
      setStart(Date.now());
      await assign(first);
    });
  }
  const course = courseFor(session?.skill_id);
  const end = async () => {
    if (session && editor === session.id) await api("sessions/" + session.id + "/end", {});
  };
  const home = () => {
    void transition(async () => {
      await end();
      enter({ kind: "board" });
      setTab(course?.tab ?? (tab.startsWith("course/") ? tab : "Home"));
      await refresh();
    });
  };
  function next(prereq?: string) {
    if (!session) return;
    void transition(async () => {
      await end();
      if (prereq) {
        await assign({ skill_id: prereq, mode: "review", difficulty: 1 });
        setBackTo(session.id);
        return;
      }
      if (backTo) {
        const previous = await api<Session>("sessions/" + backTo);
        setBackTo(null);
        enter({ kind: "session", session: previous });
        return;
      }
      const snapshot = await refresh();
      if (session.mode === "placement") {
        const placement = course ? snapshot.course_placements[course.id] : snapshot.placement_id;
        if (placement) {
          await assign({ skill_id: placement, mode: "placement", difficulty: 1 });
          return;
        }
      } else if (drill.current.length) {
        const assignment = nextDrill(drill.current, Date.now() - start);
        if (assignment) {
          await assign(assignment);
          return;
        }
      } else if (queue.current.length) {
        await assign(queue.current[0]!);
        queue.current.shift();
        return;
      } else if (session.mode === "practice" && Date.now() - start < 1800000) {
        await assign({
          skill_id: session.skill_id,
          mode: "practice",
          difficulty: session.difficulty,
        });
        return;
      }
      setTab(course?.tab ?? (tab.startsWith("course/") ? tab : "Home"));
      enter({ kind: "board" });
    });
  }
  const update = (value: Session) =>
    setRoute((previous) =>
      previous.kind === "session" && previous.session.id === value.id
        ? {
            kind: "session",
            session: {
              ...value,
              problem: previous.session.problem,
              steps:
                value.steps.length >= previous.session.steps.length
                  ? value.steps
                  : previous.session.steps,
              hint_level: Math.max(value.hint_level, previous.session.hint_level),
              hints:
                value.hint_level >= previous.session.hint_level
                  ? value.hints
                  : previous.session.hints,
              phases: { ...previous.session.phases, ...value.phases },
            },
          }
        : previous,
    );
  const ask = async (question: string, current = session) => {
    if (!current || assessment(current)) return;
    tutorRequest.current?.abort();
    const controller = new AbortController();
    tutorRequest.current = controller;
    setBusy(true);
    setFeedback("");
    try {
      const reply = await api<{ message: string }>(
        "tutor",
        { session_id: current.id, style: voice, question, step_count: current.steps.length },
        controller.signal,
      );
      if (!controller.signal.aborted) setFeedback(reply.message);
    } catch (error) {
      if (!controller.signal.aborted) setFeedback("Tutor unavailable. " + failure(error));
    } finally {
      if (!controller.signal.aborted) setBusy(false);
    }
  };
  const submit = async (latex: string) => {
    if (!session || grading.current || loading) throw Error("A step is already being checked.");
    grading.current = true;
    const path = "sessions/" + session.id;
    try {
      const step = await api<Step>(path + "/steps", { latex, hint_level: session.hint_level });
      const current = { ...session, steps: [...session.steps, step] };
      update(current);
      void ask("", current);
      if (step.verdict === "incorrect")
        void api<Session>(path)
          .then(update)
          .catch((error) => setIssue(failure(error)));
      return step;
    } finally {
      grading.current = false;
    }
  };
  const title = session?.title ?? (route.kind === "scratch" ? "Scratch notebook" : undefined);
  const host = health?.kind === "ok" ? health.snapshot.ocrHost : null;
  const ocrHost = getCadence() === "manual" ? "manual" : host;
  function go(name: string) {
    if (loading) return;
    restoring.current?.abort();
    if (location.hash.startsWith("#session-")) history.replaceState(null, "", location.pathname);
    if (inkPending) {
      setIssue("Waiting for your ink to save. Keep this session open.");
      return;
    }
    setTab(name);
  }
  return (
    <div className={styles.app} data-layout={isPortrait ? "portrait" : "landscape"}>
      <Header
        health={health}
        theme={theme}
        onToggleTheme={toggleTheme}
        onOpen={() => setSettings(true)}
        title={title}
        onEnd={title ? home : undefined}
        start={session ? start : undefined}
      >
        {!title && (
          <nav aria-label="Study" className={ui.nav}>
            {tabs.map((name) => (
              <button key={name} aria-pressed={name === tab} onClick={() => go(name)}>
                {name}
              </button>
            ))}
          </nav>
        )}
      </Header>
      {issue && (
        <div className={ui.notice} role="alert">
          {issue} <button onClick={() => setIssue("")}>Dismiss</button>
        </div>
      )}
      {loading && <progress aria-label="Opening session" />}
      {route.kind === "board" ? (
        board ? (
          <Dashboard
            board={board}
            tab={tab}
            go={go}
            theme={theme}
            onPending={setInkPending}
            ocrHost={ocrHost}
            start={begin}
            resume={resume}
          />
        ) : (
          <section className={ui.card}>
            {issue ? "Study history unavailable." : "Loading your progress…"}
            <button onClick={() => resume("scratch")}>Scratch notebook</button>
            <button
              onClick={() =>
                void transition(async () => {
                  await refresh();
                })
              }
            >
              Reconnect
            </button>
          </section>
        )
      ) : (
        <StudyContext.Provider value={session ? { session, submit } : null}>
          <main
            inert={loading}
            key={session?.id ?? "scratch"}
            className={isPortrait ? styles.bodyPortrait : styles.bodyLandscape}
          >
            {(!session || editor === session.id) && (
              <TutorPanel
                prerequisite={board?.skills.find((s) => s.id === session?.remediation_id)?.title}
                returning={!!backTo}
                isPortrait={isPortrait}
                voice={voice}
                setVoice={setVoice}
                ask={ask}
                feedback={feedback}
                busy={busy}
                update={update}
                next={next}
              />
            )}
            <NotebookView
              onReady={setEditor}
              onPending={setInkPending}
              ocrHost={ocrHost}
              theme={theme}
            />
          </main>
        </StudyContext.Provider>
      )}
      {!settings && !loading && (!session || !assessment(session)) && (
        <ExploreSelection key={session?.id ?? route.kind + tab} sessionId={session?.id} />
      )}
      {settings && <ComputeSettings onClose={() => setSettings(false)} />}
    </div>
  );
}
