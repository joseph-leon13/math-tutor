# Notebook Tutor

Notebook Tutor pairs a stylus notebook with a Socratic tutor. Write a step, check how the app read your handwriting, then ask for a hint. SymPy determines whether the math is correct. A local language model uses that verdict to ask a follow-up question.

Start with a [reading guide](#reading-before-practice) or jump into a [course](#courses-and-practice). The curriculum spans algebra, calculus, linear algebra, statistics, machine learning and neural networks. Each of the 94 graded skills has nine assignments across three difficulty levels.

## How a handwritten step is checked

Suppose you write `f′(x) = 2x`. A missed prime changes the mathematical claim. **Ink read as** lets you inspect the transcription and **Fix reading** lets you correct it. The app never inserts a missing prime on its own.

```mermaid
flowchart TD
    Pen[Write a line] --> OCR[Recognize handwriting locally]
    OCR --> Clean[Clean up LaTeX and flag ambiguous marks]
    Clean --> Preview{Does the reading match?}
    Preview -->|No| Fix[Fix reading or request a second reading]
    Fix --> Preview
    Preview -->|Yes| Confirm[Confirm and check]
    Typed[Type a step] --> Verify
    Confirm --> Verify[Check against the assignment with SymPy]
    Verify --> Record[Record the step and verdict]
    Record --> Tutor[Generate a Socratic question locally]
    Record --> Progress[Update practice history]
```

## Architecture

The browser keeps ink on the device. The backend stores study history and routes OCR and tutoring independently. If one model becomes unavailable, the other role can stay on its current machine.

```mermaid
flowchart LR
    subgraph ThinkPad
        UI[React notebook] --> Ink[(IndexedDB)]
        UI -->|HTTP| API[FastAPI]
        API --> Math[SymPy verifier]
        API --> DB[(SQLite)]
        API --> Router[Model router]
        Router --> Gateway[Local inference gateway]
    end
    subgraph Spark
        ST[Mistral 5 Nano tutor]
        SO[PaddleOCR-VL]
    end
    subgraph Desktop
        DT[Gemma tutor]
        DOCR[PaddleOCR-VL on CPU]
    end
    Gateway -->|Primary tutor| ST
    Gateway -->|Primary OCR| SO
    Gateway -.->|Fallback tutor| DT
    Gateway -.->|Fallback OCR| DOCR
```

## First installation

Install Node.js 24, Python 3.12 and uv. From a fresh checkout, build the browser client and prepare the backend.

```bash
(cd frontend && npm ci && npm run build)
(cd backend && uv sync && cp -n .env.example .env)
```

Set the model endpoints and credentials in `backend/.env` using the [backend configuration](backend/README.md) and [model serving instructions](docs/MODEL-SERVING-REQUEST.md). Keep this file private. The first frontend build downloads NumPy and verifies it against the pinned Pyodide lock file. Python runs from local assets during study.

## Run on the ThinkPad

For daily use, run `python3 ops/launch.py` from the repository root to start missing services and open [Notebook Tutor](http://127.0.0.1:4173/). Keep the terminal open if it started services. `python3 ops/launch.py --check` checks both services without opening a window. Rebuild after frontend updates.

To run the backend directly, use

```bash
cd backend
uv run uvicorn notebook_tutor.main:app --host 127.0.0.1 --port 8765
```

The backend also serves the built app on port 8765. Startup applies SQLite migrations.

**Keep the same Chromium profile, hostname and port for your ink.** The original preview notebook lives at [127.0.0.1:4173](http://127.0.0.1:4173/#scratch). For that origin run `cd frontend && npm run preview -- --host 127.0.0.1 --strictPort` in a second terminal. Development uses `npm run dev` on port 5173. These clients share the backend but have separate browser storage.

- SQLite in `backend/data/tutor.sqlite3` stores sessions, confirmed steps, phase submissions, progress, scheduling and machine preferences.
- IndexedDB holds pages and strokes. Browser local storage holds margin marks, drafts, seminar notes and ink cadence. Back up the browser profile along with the database. Clearing site data removes local ink.
- If a save fails, keep the page open and use **Retry save**. The app blocks session changes until the write succeeds.

## Backups and recovery

There are two parts. Keep both files private. They contain personal work.

1. In **Notebooks → Back up or restore ink**, export ink and notes from each origin you use. Close other editors before restoring a trusted file. New pages are appended, identical pages are skipped on reimport, and existing drafts take priority. Rerun restored seminar experiments. A second tab cannot edit the same notebook while the first tab owns it. Use a loopback address or HTTPS so Chromium can provide Web Locks.
2. Copy study history using the online SQLite backup API. The commands below use the backend directory. Choose a new name each time.

```bash
cd backend
.venv/bin/python -m notebook_tutor.db.archive data/backups/study.sqlite3
# Recovery drill into a new file
.venv/bin/python -m notebook_tutor.db.archive --restore data/backups/study.sqlite3 data/recovered.sqlite3
```

Both commands check database integrity and refuse to overwrite files. To use a recovered copy, stop the backend and set `TUTOR_DATABASE_PATH` in the backend environment to the absolute path of the recovered database before restarting. An existing entry in `backend/.env` takes precedence over the shell. Keep the prior database until you have checked the recovered sessions and ink. Keep a separate copy off the laptop to protect against drive loss.

## Study

1. Choose **Find my starting point** for placement or **Drills** for guided practice. Placement advances after two clean passes of increasing difficulty per topic. A missed topic moves to practice. **Scratch notebook** reopens the original derivative exercise without changing progress.
2. Write one step per line. On Spark a pen lift triggers recognition after the local save. On desktop tap **Check my work**. Select an older line and tap Check to reread it. **Fix reading** appears beside the OCR preview. Check primes and radicals before **Confirm & check**. The app never inserts a missing prime. Use **Second reading** to compare a local vision transcription before choosing. **Group whole page** combines separated parts of one expression, useful for stacked fractions. Keep unrelated work on another page. **Pen only** blocks finger and mouse marks while retaining two-finger scrolling. Collapse the tutor in portrait to pin the problem above a larger writing area.
3. In a drill use **Claim**, **Derive**, **Experiment** and the two **Defense** questions. Guide, Quiz and Explain change the tutor's style. Review quoted rubric evidence and correct the checkboxes before saving. Python runs on request in a disposable worker. Run only trusted code. The browser reports assertion results to the personal backend.
4. The planner divides 30 minutes among selected topics and changes topics between problems. End a session to return Home. **Notebooks** reopens individual problems with pages and history. Reloading the same tab preserves the timer, tutor mode and remaining plan. Opening a problem from the archive starts a fresh timer.
5. Mastery requires two scores of at least 80% separated by 24 hours, or the two placement passes. A verified final answer is required. Derivation carries 55 parts, experiment 20, claim 5 and each defense 10. Practice normalizes over attempted phases and caps the result at the derivation score before hint penalties. A miss or a hint caps that attempt below mastery. FSRS schedules reviews. After two misses a prerequisite review is offered where available.
6. **Review** includes a five-week mini-qualifying exam after three topics have graded attempts. Use ink and code without assistance. **Seminar** opens after mastery of a graduate bridge topic. Paste an excerpt, reconstruct its result, compare and ask for a local challenge. Each month has a notebook, a quadratic descent experiment and space to reproduce your own paper with your own assertions.
7. Open the compute pill to inspect both roles, reorder machines, mark one away or choose manual OCR. Tutor and OCR can fail over independently.

## Reading before practice

Select **Guides**, or choose **Read guide** on a subject card. All 21 guides are open from the start. Use **Glossary** to find terminology, symbols and definitions across the 113 chapters. Select a result to see a worked example. The browser remembers the last chapter. Reading, revealing an answer or changing a diagram has no effect on grades or mastery.

- [Data science & machine learning](http://127.0.0.1:4173/?guide=ml) follows an email classifier from features to loss and a weight update. Later chapters cover trees, clustering, embeddings, evaluation, convolution and attention.
- [Neural networks](http://127.0.0.1:4173/?guide=neural) starts with a tiny ink grid. Select a matrix row to trace the connections. In chapter 6, step through both passes and apply an update, then compare the next prediction. The examples use half squared error and include the output activation derivative when propagating to the hidden unit. Page references refer to the owner's 223-page PDF of Tariq Rashid’s _Make Your Own Neural Network_. The diagrams are drawn locally and the PDF is not needed to read the guide.

## Explore a passage

Select text in a guide, course or practice notebook, or tap a typeset formula. The exploration panel shows exactly what you picked. Choose **Explain simply**, **Step by step**, **Show an example** or **Go deeper**, or type a question. Press Enter to ask, Shift+Enter for a new line and Escape to close. Use the double arrow to move the panel.

**Search guides** looks up local definitions and worked examples without calling a model. Asking the tutor sends the selection, nearby lesson context and up to four recent exchanges to the local tutor. During practice, it also receives the student-facing problem. A new selection starts a new conversation. The panel does not record grades and is disabled in placement and exams.

## Courses and practice

Every subject card on the mastery map has **Open course** for lessons and graded practice and **Read guide** for independent reading. Open [Data science & ML](http://127.0.0.1:4173/?course=ml) or [Neural networks](http://127.0.0.1:4173/?course=nn) to begin either course without algebra placement. Each has its own diagnostic sequence, notebook problems, hints, Python experiments and spaced review. The 13 ML lessons and 9 neural network lessons add 198 numerical assignments. Write an exact equation such as `x = 2/15` and check the reading before submitting. You can preview locked lessons and jump to the required prerequisites.

## Statistics course

Open **Statistics** to start with the arithmetic mean or select **Statistics placement** to find a starting point independently of algebra. Read any of the 36 lessons. Each includes a worked example, a question to think through before revealing the explanation, and a Python experiment. Selected lessons have interactive graphs. Try increasing the sample size in **Confidence intervals for a mean** and watch the margin shrink.

Choose **Practice with tutor** on an unlocked lesson. If practice is locked, follow the prerequisite buttons. For a numerical question, write an equation with an exact value, such as `x = (4+1+4)/3` for the mean of 4, 1 and 4. Check the recognition before submitting. SymPy compares your equation with a hidden reference. This grades the numerical work. It cannot assess a free-form statistical argument. Reading ahead doesn't change mastery.

The 324 statistics assignments cover descriptive statistics, distributions, sampling, intervals, hypothesis tests, Bayesian inference, regression, ANOVA, chi-square tests and statistical learning.

## Coverage

The [catalog](backend/src/notebook_tutor/curriculum/catalog.py) has 94 skills and 846 verified assignments. Each skill has three difficulty levels with distinct stretch problems. It uses scalar problems, code and rubric questions. **Labs** adds 19 structured exercises outside mastery. Use one page per answer, then tap Check. Labs accept confirmed handwriting or typed entries for matrices, probability, statistics, gradients, Jacobians, Hessians, a double integral and two initial value problems. Enter matrix rows with commas between cells and semicolons between rows or use LaTeX matrix notation. Polynomial and exponential input is deliberately bounded. The broader [curriculum design](docs/design/CURRICULUM.md) remains a roadmap. Arbitrary handwritten matrix derivations, general ODEs and interval-based trigonometric solving are outside the current reader. Seminar notes and custom assertions are self-assessment.

## Verify

Use the [project checks](CLAUDE.md) and run these commands from the root.

```bash
(cd frontend && npm test)
node ops/pen_replay.mjs --soak
python3 ops/ink_eval.py
```

The replay creates a temporary backend, database and headless Chromium profile. It requires Chromium, installed dependencies, a reachable local OCR host and the owner's private `backend/data/ink-eval/strokes.json`. It replays trusted pen input with recorded paths, timing and pressure, checks OCR correction and confirmation, simulates a storage failure, retries and restores a page. With `--study` it also grades two handwritten equations and checks marks, ink and history after reload. With `--soak` it also exercises 38 page changes, three reloads, rotation, finger suppression, duplicate tabs, backup recovery into a second temporary profile, a guide bookmark, a neural network update and a handwritten answer in the statistics course. This is an accelerated test. Physical pressure calibration, palm contact and pen buttons still need hardware checks.

The separate [handwriting evaluation](docs/INK.md) uses the running backend on 8765 and private labeled crops. Keep the samples out of git. Replay measures application behavior on known examples. New handwriting is useful for evaluating recognition on unseen examples.
