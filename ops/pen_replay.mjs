// Run "node ops/pen_replay.mjs" with Node 24, installed dependencies, local
// handwriting samples and a reachable OCR host. No running app is required.
// Replays the first labelled example through Chromium's trusted pen input path.
// Add --study for a guided algebra drill and a persistence check after reload.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { mkdtemp, readFile, readdir, rm, stat } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { setTimeout as sleep } from "node:timers/promises";
import {
  PEN_PRESSURE_CEILING,
  PEN_PRESSURE_FLOOR,
  PEN_PRESSURE_GAMMA,
} from "../frontend/src/features/notebook/input/palmRejection.ts";

// --soak includes --study, rotation, locking and recovery into a second empty profile.
const soak = process.argv.includes("--soak");
const study = soak || process.argv.includes("--study");
assert.ok(
  process.argv.slice(2).every((arg) => arg === "--study" || arg === "--soak"),
  "Usage: node ops/pen_replay.mjs [--study | --soak]",
);
const source = new URL(
  "../backend/data/ink-eval/strokes.json",
  import.meta.url,
);
const samples = JSON.parse(await readFile(source, "utf8"));
const strokes = samples.slice(0, 13).filter((_, i) => i !== 7);
assert.equal(strokes.length, 12, "Missing first handwriting sample");
const root = fileURLToPath(new URL("../", import.meta.url));
const workspace = await mkdtemp(resolve(tmpdir(), "notebook-replay-"));

const children = new Set();
const interrupted = new AbortController();
for (const signal of ["SIGINT", "SIGTERM"]) {
  process.once(signal, () =>
    interrupted.abort(new Error("Replay interrupted by " + signal)),
  );
}

function launch(command, args, options) {
  interrupted.signal.throwIfAborted();
  const { longRunning, ...spawnOptions } = options;
  const child = spawn(command, args, spawnOptions);
  children.add(child);
  child.once("error", (error) => interrupted.abort(error));
  child.once("exit", (code, signal) => {
    if (!children.delete(child)) return;
    if (code !== 0 || longRunning) {
      interrupted.abort(
        new Error(command + " exited unexpectedly (" + (signal ?? code) + ")"),
      );
    }
  });
  return child;
}

async function stop(child) {
  children.delete(child);
  if (child.exitCode !== null || child.signalCode !== null || !child.pid)
    return;
  const exited = once(child, "exit");
  child.kill();
  const timer = setTimeout(() => child.kill("SIGKILL"), 5000);
  try {
    await exited;
  } finally {
    clearTimeout(timer);
  }
}

async function startIsolatedApp() {
  const frontend = join(root, "frontend");
  const build = launch(
    process.execPath,
    [
      join(frontend, "node_modules/vite/bin/vite.js"),
      "build",
      "--outDir",
      join(workspace, "dist"),
      "--emptyOutDir",
      "--logLevel",
      "warn",
    ],
    { cwd: frontend, stdio: "inherit" },
  );
  await once(build, "exit");
  const backend = join(root, "backend");
  launch(
    join(backend, ".venv/bin/python"),
    [join(root, "ops/pen_server.py"), workspace],
    { cwd: backend, stdio: "inherit", longRunning: true },
  );
  const port = await until("private server socket", async () => {
    try {
      return Number(await readFile(join(workspace, "port"), "utf8"));
    } catch (error) {
      if (error.code !== "ENOENT") throw error;
      return null;
    }
  });
  assert.ok(Number.isInteger(port) && port > 0 && port <= 65535);
  const origin = "http://127.0.0.1:" + port;
  const host = await until(
    "server and active OCR role",
    async () => {
      let response;
      try {
        response = await fetch(origin + "/api/v1/health", {
          signal: AbortSignal.timeout(2000),
          redirect: "error",
        });
      } catch (error) {
        if (error.cause?.code === "ECONNREFUSED") return null;
        throw error;
      }
      assert.ok(response.ok, "Private server health failed");
      return (await response.json()).router.active_roles.ocr;
    },
    30000,
  );
  assert.ok(
    (await stat(join(workspace, "replay.sqlite3"))).size > 0,
    "Missing temporary database",
  );
  console.log("Isolated replay", origin, host);
  return { origin, host };
}

async function until(label, probe, timeout = 15000) {
  const deadline = performance.now() + timeout;
  while (performance.now() < deadline) {
    interrupted.signal.throwIfAborted();
    const value = await probe();
    if (value) return value;
    await sleep(75);
  }
  throw new Error("Timed out waiting for " + label);
}

async function replay({ origin, host }, backup) {
  const profile = join(workspace, backup ? "restore" : "chromium");
  launch(
    "chromium",
    [
      "--headless",
      "--no-first-run",
      "--disable-background-networking",
      "--disable-sync",
      "--remote-debugging-port=0",
      "--user-data-dir=" + profile,
      "--window-size=1440,960",
      "about:blank",
    ],
    { stdio: "ignore", longRunning: true },
  );
  let socket;
  try {
    const port = await until("Chromium debugging port", async () => {
      try {
        return (
          await readFile(join(profile, "DevToolsActivePort"), "utf8")
        ).split("\n")[0];
      } catch (error) {
        if (error.code !== "ENOENT") throw error;
        return null;
      }
    });
    const tabs = await (
      await fetch("http://127.0.0.1:" + port + "/json/list")
    ).json();
    socket = new WebSocket(
      tabs.find((tab) => tab.type === "page").webSocketDebuggerUrl,
    );
    await once(socket, "open");
    const pending = new Map();
    socket.onclose = () => {
      for (const { timer, reject } of pending.values()) {
        clearTimeout(timer);
        reject(new Error("Chromium disconnected during replay"));
      }
      pending.clear();
    };
    const checks = [];
    const steps = [];
    let sequence = 0;
    socket.onmessage = (event) => {
      const { id, result, error, method, params } = JSON.parse(event.data);
      if (
        method === "Network.requestWillBeSent" &&
        params.request.url === origin + "/api/v1/check"
      ) {
        checks.push(JSON.parse(params.request.postData).steps_latex);
      }
      if (
        method === "Network.requestWillBeSent" &&
        params.request.method === "POST" &&
        params.request.url.endsWith("/steps")
      ) {
        steps.push({
          url: params.request.url,
          body: JSON.parse(params.request.postData),
        });
      }
      if (!pending.has(id)) return;
      const { resolve, reject, timer } = pending.get(id);
      clearTimeout(timer);
      pending.delete(id);
      if (error) reject(new Error(error.message));
      else resolve(result);
    };
    const call = (method, params = {}) =>
      new Promise((resolve, reject) => {
        const id = ++sequence;
        const timer = setTimeout(
          () => reject(new Error("CDP timeout: " + method)),
          15000,
        );
        pending.set(id, { resolve, reject, timer });
        socket.send(JSON.stringify({ id, method, params }));
      });
    const evaluate = async (expression) => {
      const reply = await call("Runtime.evaluate", {
        expression,
        returnByValue: true,
        awaitPromise: true,
      });
      if (reply.exceptionDetails)
        throw new Error(
          reply.exceptionDetails.exception?.description ??
            reply.exceptionDetails.text,
        );
      return reply.result.value;
    };
    const waitFor = (label, expression) =>
      until(label, () => evaluate(expression));
    const click = async (label) => {
      const point = await waitFor(
        label,
        `(()=>{
      const node=Array.from(document.querySelectorAll("button,summary")).find(button=>!button.disabled && button.checkVisibility() && (button.getAttribute("aria-label")===${JSON.stringify(label)} || button.innerText.trim()===${JSON.stringify(label)}));
      if(!node)return;
      node.scrollIntoView({block:"nearest"});
      const {left,top,width,height}=node.getBoundingClientRect();
      return {x:left+width/2,y:top+height/2};
    })()`,
      );
      for (const type of ["mousePressed", "mouseReleased"]) {
        await call("Input.dispatchMouseEvent", {
          type,
          button: "left",
          buttons: type === "mousePressed" ? 1 : 0,
          clickCount: 1,
          ...point,
        });
      }
    };

    await call("Network.enable");

    const canvas = 'document.querySelector("canvas[role=img]")';
    const bar = "document.querySelector('[aria-label=\"Ink read as\"]')";
    const inkAt = (y, height) =>
      `${canvas}?.previousElementSibling.getContext("2d").getImageData(0,${y},360,${height}).data.some((v,i)=>i%4===3&&v>0)`;
    const preview = bar + '?.querySelector(".katex annotation")?.textContent';
    const pixels = inkAt(0, 150);
    const page =
      "document.querySelector('[aria-label=\"Pages\"]')?.textContent";
    const atPage = (index, total = 4) =>
      page + '.includes("Page ' + index + " of " + total + '") && !!' + canvas;
    const archiveStatus =
      'document.querySelector("details[open] [role=status]")?.textContent';
    async function openArchive() {
      await click("Notebooks");
      await click("Back up or restore ink");
      await waitFor(
        "backup panel",
        'document.querySelector("input[type=file]")?.checkVisibility()',
      );
    }
    async function download() {
      const folder = await mkdtemp(join(workspace, "downloads-"));
      await call("Browser.setDownloadBehavior", {
        behavior: "allow",
        downloadPath: folder,
      });
      await click("Export ink and notes");
      await waitFor(
        "confirmed export",
        archiveStatus + '.includes("exported")',
      );
      const name = await until("archive download", async () =>
        (await readdir(folder)).find((filename) => filename.endsWith(".json")),
      );
      const file = join(folder, name);
      const archive = JSON.parse(await readFile(file, "utf8"));
      return { file, archive };
    }
    if (backup) {
      await call("Page.navigate", { url: origin + "/" });
      await waitFor(
        "fresh restore profile",
        'document.querySelector("main")?.innerText.includes("Mastery map")',
      );
      await evaluate("document.fonts.ready.then(()=>true)");
      await openArchive();
      const { root } = await call("DOM.getDocument");
      const { nodeId } = await call("DOM.querySelector", {
        nodeId: root.nodeId,
        selector: "input[type=file]",
      });
      for (const count of [backup.archive.pages.length, 0]) {
        await call("DOM.setFileInputFiles", { nodeId, files: [backup.file] });
        await waitFor(
          "restore of " + count + " new pages",
          archiveStatus + '.startsWith("Restored ' + count + ' new pages")',
        );
      }
      // Restored page IDs are fresh. Compare ordered stroke lists and notes.
      const actual = (await download()).archive;
      const contents = (archive) => ({
        books: Object.fromEntries(
          archive.notebooks.map((book) => [
            book.id,
            {
              current: book.currentIndex,
              strokes: book.pageIds.map(
                (id) => archive.pages.find((p) => p.id === id).strokes,
              ),
            },
          ]),
        ),
        notes: Object.fromEntries(archive.notes),
      });
      assert.ok(
        JSON.stringify(contents(actual).books) ===
          JSON.stringify(contents(backup.archive).books),
        "Changed ink or page order after restore",
      );
      assert.deepEqual(contents(actual).notes, contents(backup.archive).notes);
      await evaluate('location.hash="#session-' + backup.id + '"');
      await call("Page.reload");
      await waitFor("restored guided ink", atPage(2) + " && " + pixels);
      await waitFor("restored checks", backup.marks + '==="!✓"');
      console.log("PASS backup recovery", {
        pages: actual.pages.length,
        notes: actual.notes.length,
        reimported: 0,
      });
      await click("End session");
      await click("Home");
      await click("Data science & ML course →");
      await waitFor(
        "ML course",
        'document.querySelector("article small")?.textContent.includes("1 of 13")',
      );
      await click("Read the Data science & ML guide →");
      await click("Neural networks →");
      const chapter = 'document.querySelector("article h1")?.textContent';
      await waitFor(
        "network input",
        chapter + '==="From handwriting to input numbers"',
      );
      await evaluate(`(()=>{
        const range = new Range();
        range.selectNodeContents(document.querySelector("article dt"));
        getSelection().removeAllRanges();
        getSelection().addRange(range);
      })()`);
      await waitFor(
        "explore selected term",
        'document.querySelector("[data-explore] blockquote")?.textContent==="Input layer"',
      );
      await click("Search guides");
      await waitFor(
        "local reference",
        'document.querySelector("[data-explore] summary")?.textContent.includes("From handwriting")',
      );
      await click("Close exploration");
      const point = await evaluate(`(()=>{
        getSelection().removeAllRanges();
        const math=document.querySelector("article li .katex-html");
        math.scrollIntoView({block:"center"});
        const {left,top,width,height}=math.getBoundingClientRect();
        return {x:left+width/2,y:top+height/2};
      })()`);
      for (const type of ["mousePressed", "mouseReleased"]) {
        await call("Input.dispatchMouseEvent", {
          type,
          ...point,
          pointerType: "pen",
          button: "left",
          clickCount: 1,
        });
      }
      await waitFor(
        "pen-selected formula",
        'document.querySelector("[data-explore] blockquote [data-tex]")?.dataset.tex===document.querySelector("article li [data-tex]").dataset.tex',
      );
      await click("Close exploration");
      console.log("PASS selection, guide search and pen-selected LaTeX");
      await click("Pixel 1");
      await waitFor(
        "edited pixels",
        'document.querySelector("article output")?.textContent.includes("(0, 0, 1, 0)")',
      );
      await click("Next chapter →");
      await click("Home");
      await click("Guides");
      await waitFor(
        "guide bookmark",
        chapter + '==="Initialize the connections"',
      );
      await click("Next chapter →");
      await click("Next chapter →");
      for (const stage of [
        "Forward pass",
        "Loss",
        "Backpropagation",
        "Gradient descent",
        "Apply update",
        "Forward pass",
      ]) {
        await click(stage + " →");
      }
      await waitFor(
        "updated network",
        'document.querySelector("article output")?.textContent.includes("0.63712")',
      );
      console.log("PASS guide bookmark and neural network update");
      await click("Statistics");
      await waitFor(
        "statistics illustration",
        'document.querySelector("article input[type=range]")?.value==="10"',
      );
      await click("Practice with tutor →");
      await waitFor(
        "statistics notebook",
        canvas + ' && document.body.innerText.includes("[4, 1, 4]")',
      );
      await write(equation(3, 0));
      await waitFor(
        "statistics ink stored",
        pixels +
          " && !" +
          bar +
          '.innerText.includes("Waiting for local save")',
      );
      if (host !== "spark") await click("Check my work");
      const reading = await waitFor("statistics reading", preview);
      if (reading !== "x=3") await fix("x=3");
      assert.equal(steps.length, 0);
      await click("Confirm & check");
      await waitFor(
        "mean verified",
        bar +
          '?.querySelector("[role=status]")?.textContent.startsWith("Correct")',
      );
      assert.equal(steps.length, 1);
      const saved = await (
        await fetch(steps[0].url.replace(/\/steps$/, ""))
      ).json();
      assert.equal(saved.skill_id, "stats.mean");
      assert.equal(saved.steps[0].is_final, true);
      assert.equal(saved.problem.expression, "x");
      console.log("PASS statistics tutorial", { reading, verified: "x=3" });
      return;
    }
    await call("Page.navigate", { url: origin + "/#scratch" });
    await waitFor("scratch notebook", canvas + " && !!" + bar);
    await evaluate(
      `window.trustedPenDowns=0; document.addEventListener("pointerdown",e=>{if(e.isTrusted&&e.pointerType==="pen")window.trustedPenDowns++})`,
    );
    await evaluate("document.fonts.ready.then(()=>true)");
    async function write(line) {
      const start = performance.now();
      for (const stroke of line) {
        const { left, top } = await evaluate(
          canvas + ".getBoundingClientRect().toJSON()",
        );
        await Promise.all(
          stroke.points.map(async (point, index) => {
            const elapsed = performance.now() - start;
            const remaining = point.t - line[0].points[0].t - elapsed;
            if (remaining > 0)
              await sleep(remaining, undefined, { signal: interrupted.signal });
            const type =
              index === 0
                ? "mousePressed"
                : index === stroke.points.length - 1
                  ? "mouseReleased"
                  : "mouseMoved";
            const normalized = Math.max(
              0,
              (point.pressure - PEN_PRESSURE_FLOOR) / (1 - PEN_PRESSURE_FLOOR),
            );
            return call("Input.dispatchMouseEvent", {
              type,
              pointerType: "pen",
              button: "left",
              buttons: type === "mouseReleased" ? 0 : 1,
              clickCount: type === "mouseMoved" ? 0 : 1,
              force:
                type === "mouseReleased"
                  ? 0
                  : PEN_PRESSURE_CEILING *
                    normalized ** (1 / PEN_PRESSURE_GAMMA),
              x: left + point.x,
              y: top + point.y,
            });
          }),
        );
      }
    }
    await write(strokes);
    assert.equal(await evaluate("window.trustedPenDowns"), strokes.length);
    await waitFor("visible committed ink", pixels);
    const stored = `new Promise((resolve,reject)=>{
    const open=indexedDB.open("notebook-tutor");
    open.onerror=()=>reject(open.error);
    open.onsuccess=()=>{
      const query=open.result.transaction("pages").objectStore("pages").getAll();
      query.onerror=()=>reject(query.error);
      query.onsuccess=()=>{open.result.close();resolve(query.result.some(page=>page.strokes.length===${strokes.length}));};
    };
  })`;
    await waitFor("all strokes in IndexedDB", stored);
    if (host !== "spark") await click("Check my work");
    const latex = await waitFor("KaTeX reading", preview);
    const prime = /^f(?:'|′|\^\{?\\prime\}?)\(x\)=2x$/;
    if (!prime.test(latex.replaceAll(" ", ""))) {
      assert.match(
        await evaluate(bar + ".innerText"),
        /prime may be missing/i,
        "OCR lost the prime without warning",
      );
    }
    async function fix(corrected) {
      await click("Fix reading");
      await waitFor(
        "LaTeX editor",
        'document.activeElement.getAttribute("aria-label")==="Edit LaTeX"',
      );
      await evaluate("document.activeElement.select()");

      await call("Input.insertText", { text: corrected });
      await waitFor(
        "edited preview",
        preview + "===" + JSON.stringify(corrected),
      );
    }
    const corrected = "f'(x)=2x";
    await fix(corrected);
    assert.deepEqual(checks, [], "Graded before confirmation");
    await click("Confirm & check");
    const verdict = await waitFor(
      "SymPy verdict",
      bar + '?.querySelector("[role=status]")?.textContent',
    );
    assert.match(
      verdict,
      /^Incorrect\b/i,
      "2x is not the derivative of x² exp(3x)",
    );
    assert.deepEqual(checks, [[corrected]]);
    assert.equal(
      await evaluate(bar + `?.querySelector('button:disabled')?.innerText`),
      "Checked",
      "A second tap could duplicate a confirmed attempt",
    );
    // Inject a write failure inside the disposable profile only.
    await evaluate(`window.transactionBeforeTest=IDBDatabase.prototype.transaction;
      IDBDatabase.prototype.transaction=function(...args){
        if(args[1]==="readwrite") throw Error("Simulated write failure");
        return window.transactionBeforeTest.apply(this,args);
      }`);
    await click("New page");
    await waitFor(
      "storage warning",
      'document.body.innerText.includes("Retry save")',
    );
    await click("End session");
    await waitFor(
      "navigation blocked",
      'document.body.innerText.includes("Waiting for your ink to save")',
    );
    await evaluate(
      "IDBDatabase.prototype.transaction=window.transactionBeforeTest",
    );
    await click("Retry save");
    await waitFor(
      "storage restored",
      '!document.body.innerText.includes("Retry save")',
    );
    await click("Dismiss");
    await waitFor(
      "blank new page",
      canvas + " && !" + pixels + " && !" + preview,
    );
    await click("Previous page");
    await waitFor("restored ink", pixels);
    assert.ok(await evaluate(stored));
    console.log("PASS", {
      host,
      trustedPenStrokes: strokes.length,
      latex,
      corrected,
      verdict,
      pages: "blank then restored",
    });
    if (study) return await guidedDrill();
    async function guidedDrill() {
      await click("End session");
      await waitFor(
        "home",
        'document.querySelector("main")?.innerText.includes("Mastery map")',
      );
      await click("Drills");
      await waitFor(
        "guided drill",
        'document.querySelector("aside select")?.value==="Guide"',
      );
      await click("Start drill →");
      const id = await waitFor(
        "guided session",
        "location.hash.match(/^#session-([0-9a-f-]{36})$/)?.[1]",
      );
      const url = origin + "/api/v1/sessions/" + id;
      const session = await (await fetch(url)).json();
      assert.equal(session.skill_id, "algebra.linear");
      assert.equal(session.problem.expression, "2x+2=6");
      await waitFor(
        "fresh session page",
        page + '.includes("Page 1 of 1") && !!' + canvas,
      );
      assert.equal(
        await evaluate(pixels),
        false,
        "Scratch ink leaked into the drill",
      );
      await click("New page");
      await waitFor(
        "second page",
        page + '.includes("Page 2 of 2") && !!' + canvas,
      );
      assert.equal(await evaluate(pixels), false);
      const marks = `(()=>{
   const paper=${canvas}?.parentElement;
   if(!paper)return "";
   const bounds=paper.getBoundingClientRect();
   return Array.from(paper.querySelectorAll("svg g")).map(g=>{
     const symbol=g.querySelector("text");
     if(!symbol?.checkVisibility())return "";
     const rect=symbol.getBoundingClientRect();
     if(rect.top<bounds.top||rect.bottom>bounds.bottom||rect.left<bounds.left||rect.right>bounds.left+60)return "";
     if(symbol.textContent==="!"&&!g.querySelector("rect")?.checkVisibility())return "";
     return symbol.textContent;
   }).join("");
 })()`;
      const expected = [
        ["x=3", "incorrect"],
        ["x=2", "correct"],
      ];
      const history =
        'Array.from(document.querySelectorAll("article[data-verdict]"),card=>[card.querySelector(".katex annotation")?.textContent,card.dataset.verdict]).reverse()';
      const readings = [];
      for (const [i, [latex, verdict]] of expected.entries()) {
        await write(equation(i === 0 ? 3 : 2, i * 100));
        await waitFor(
          "saved equation",
          bar + '.innerText.includes("Waiting for local save")===false',
        );
        if (host !== "spark") await click("Check my work");
        const reading = await waitFor("equation reading", preview);
        readings.push(reading);
        if (reading !== latex) await fix(latex);
        assert.equal(steps.length, i, "Graded a step before confirmation");
        await click("Confirm & check");
        await waitFor(
          verdict + " feedback",
          bar +
            '?.querySelector("[role=status]")?.textContent.toLowerCase().startsWith("' +
            verdict +
            '")',
        );
        assert.equal(steps.length, i + 1);
        assert.deepEqual(steps[i], {
          url: url + "/steps",
          body: { latex, hint_level: 0 },
        });
        await waitFor(
          "visible margin marks",
          marks + '==="' + (i === 0 ? "!" : "!✓") + '"',
        );
        assert.deepEqual(await evaluate(history), expected.slice(0, i + 1));
      }
      assert.equal(checks.length, 1, "Guided grading hit the scratch endpoint");
      assert.equal(
        await evaluate("window.trustedPenDowns"),
        strokes.length + 10,
      );
      await click("Earlier steps · 1");
      assert.equal(
        await evaluate(
          'document.querySelector("details[open] article[data-verdict=incorrect]")?.checkVisibility()',
        ),
        true,
      );
      const saved = await (await fetch(url)).json();
      assert.deepEqual(
        saved.steps.map((step) => [step.latex, step.verdict]),
        expected,
      );
      await click("Quiz");
      const plan = await waitFor(
        "active timed drill",
        "history.state?.voice==='Quiz' && history.state",
      );
      assert.equal(plan.drill[0].skill_id, session.skill_id);
      await call("Page.reload");
      await waitFor(
        "guided notebook after reload",
        "window.trustedPenDowns===undefined && " +
          page +
          '.includes("Page 2 of 2") && ' +
          pixels,
      );
      for (const y of [30, 130])
        await waitFor("both equations repainted after reload", inkAt(y, 60));
      assert.equal(await evaluate("location.hash"), "#session-" + id);
      assert.deepEqual(
        await evaluate("history.state"),
        plan,
        "Lost the timed drill",
      );
      await waitFor(
        "restored tutor mode",
        `Array.from(document.querySelectorAll("button[aria-pressed=true]")).some(b=>b.innerText==="Quiz")`,
      );
      assert.deepEqual(await evaluate(history), expected);
      await waitFor("restored margin marks", marks + '==="!✓"');
      assert.equal(steps.length, 2, "Regraded on reload");
      console.log("PASS guided drill", {
        readings,
        steps: expected,
        marks: "!✓",
        restored: true,
      });
      if (soak) return await cyclePages(id, marks);
    }

    async function cyclePages(id, marks) {
      // A second editor on the same origin must see the lock before any grading UI mounts.
      await evaluate(`(()=>{
        const frame=document.createElement('iframe');
        frame.id='duplicate';frame.src=location.href;
        document.body.appendChild(frame);
      })()`);
      const duplicate = "document.getElementById('duplicate').contentDocument";
      await waitFor(
        "duplicate editor warning",
        duplicate + ".body?.innerText.includes('open in another tab')",
      );
      assert.equal(
        await evaluate(
          duplicate +
            `.querySelectorAll('canvas,input[aria-label="Typed LaTeX"],[aria-label="Tutor"]').length`,
        ),
        0,
      );
      await evaluate("document.getElementById('duplicate').remove()");
      await click("Pen only");
      await waitFor(
        "pen mode",
        "Array.from(document.querySelectorAll('button[aria-pressed=true]')).some(b=>b.innerText==='Pen only')",
      );
      for (const [width, height, index, offset] of [
        [960, 1440, 3, 0],
        [1440, 960, 4, 100],
      ]) {
        const layout = width < height ? "portrait" : "landscape";
        await call("Emulation.setDeviceMetricsOverride", {
          width,
          height,
          deviceScaleFactor: 1,
          mobile: false,
        });
        await waitFor(
          layout + " layout",
          '!!document.querySelector("[data-layout=' + layout + ']")',
        );
        await click("New page");
        await waitFor(
          "blank page " + index,
          atPage(index, index) + " && !" + inkAt(0, 220),
        );
        if (layout === "portrait") {
          await click("Collapse tutor");
          await waitFor(
            "pinned problem",
            "!!document.querySelector('[aria-label=Tutor] annotation')",
          );
          const { left, top } = await evaluate(
            canvas + ".getBoundingClientRect().toJSON()",
          );
          for (const [type, x] of [
            ["touchStart", 125],
            ["touchMove", 175],
            ["touchEnd", 175],
          ]) {
            await call("Input.dispatchTouchEvent", {
              type,
              touchPoints:
                type === "touchEnd" ? [] : [{ x: left + x, y: top + 60 }],
            });
          }
          await sleep(150);
          assert.equal(
            await evaluate(inkAt(30, 60)),
            false,
            "Finger contact created ink in pen-only mode",
          );
          await click("Expand tutor");
        }
        await write(equation(2, offset));
        await waitFor(
          layout + " pen input",
          inkAt(offset + 30, 60) +
            " && !" +
            bar +
            '.innerText.includes("Waiting for local save")',
        );
      }
      let current = 4;
      const sequence = [3, 2, 1, 2, 3, 4];
      for (let round = 1; round <= 6; round++) {
        for (const next of sequence) {
          await click(next < current ? "Previous page" : "Next page");
          current = next;
          await waitFor(
            "cycle " + round + " page " + next,
            atPage(next) +
              " && !" +
              bar +
              '.innerText.includes("Waiting for local save")',
          );
          const top = next === 2 || next === 3;
          const bottom = next === 2 || next === 4;
          await waitFor(
            "ink and marks on page " + next,
            inkAt(30, 60) +
              "===" +
              top +
              " && " +
              inkAt(130, 60) +
              "===" +
              bottom +
              " && " +
              marks +
              '==="' +
              (next === 2 ? "!✓" : "") +
              '"',
          );
        }
        if (round % 2 === 0) {
          await evaluate("window.beforeReplayReload=true");
          await call("Page.reload");
          await waitFor(
            "reloaded page four",
            "!window.beforeReplayReload && " +
              atPage(4) +
              " && " +
              inkAt(130, 60),
          );
        }
      }
      await click("Previous page");
      await click("Previous page");
      await waitFor(
        "return to graded page",
        atPage(2) +
          " && " +
          marks +
          '==="!✓" && !' +
          bar +
          '.innerText.includes("Waiting for local save")',
      );
      assert.equal(steps.length, 2, "Page cycling created new grades");
      assert.equal(checks.length, 1);
      await click("End session");
      await openArchive();
      const snapshot = await download();
      const book = snapshot.archive.notebooks.find((entry) => entry.id === id);
      assert.equal(book.currentIndex, 1);
      assert.deepEqual(
        book.pageIds.map(
          (key) =>
            snapshot.archive.pages.find((p) => p.id === key).strokes.length,
        ),
        [0, 10, 5, 5],
      );
      assert.ok(
        snapshot.archive.notes.some(([key]) => key === "ink-checks-" + id),
      );
      console.log("PASS soak", {
        pageChanges: 38,
        reloads: 3,
        layouts: ["portrait", "landscape"],
        duplicateEditor: "blocked",
        fingerInk: "blocked",
      });
      return { ...snapshot, id, marks };
    }
  } finally {
    socket?.close();
  }
}

const aborted = new Promise((_, reject) => {
  interrupted.signal.addEventListener(
    "abort",
    () => reject(interrupted.signal.reason),
    { once: true },
  );
});
try {
  const app = await Promise.race([startIsolatedApp(), aborted]);
  const backup = await Promise.race([replay(app), aborted]);
  if (soak) {
    assert.ok(backup, "Missing replay archive");
    await Promise.race([replay(app, backup), aborted]);
  }
} catch (error) {
  console.error("Replay failed:", error.message);
  process.exitCode = 1;
} finally {
  try {
    await Promise.all([...children].map(stop));
  } finally {
    await rm(workspace, { recursive: true, force: true, maxRetries: 3 });
  }
}

// Compose x = 3 and x = 2 from recorded glyphs. Preserve the original paths,
// pressure and within-stroke timings, shortening only gaps between glyphs.
function equation(digit, offset) {
  // [sample index, horizontal shift, vertical shift] in notebook coordinates.
  const glyphs = [
    [4, -60, 0],
    [5, -60, 0],
    [8, -85, 0],
    [9, -85, 0],
    digit === 3 ? [37, -70, -148] : [10, -70, 0],
  ];
  let start = 0;
  return glyphs.map(([index, dx, dy]) => {
    const sample = samples[index].points;
    const points = sample.map((point) => ({
      ...point,
      t: start + point.t - sample[0].t,
      x: point.x + dx,
      y: point.y + offset + dy,
    }));
    start = points.at(-1).t + 160;
    return { points };
  });
}
