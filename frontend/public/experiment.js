// A fresh, interruptible worker for every run. Never execute user Python on the server.
import { loadPyodide } from "./python/pyodide.mjs";
self.onmessage = async ({ data: { source, tests } }) => {
  let output = "";
  const log = (line) => {
    if (output.length < 5000) output += line + "\n";
  };
  try {
    const python = await loadPyodide({
      indexURL: new URL("./python/", self.location).href,
      stdout: log,
      stderr: log,
    });
    await python.loadPackage("numpy");
    python.runPython(source);
    try {
      python.runPython(tests);
      self.postMessage({ passed: true, output: output + "Checks passed." });
    } catch (error) {
      self.postMessage({
        passed: false,
        output: output + "Check failed.\n" + String(error).slice(-1300),
      });
    }
  } catch (error) {
    self.postMessage({ output: output + String(error).slice(-1400) });
  }
};
