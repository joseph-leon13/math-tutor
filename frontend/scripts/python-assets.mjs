// Materialize only the runtime files. No Python assets are fetched at study time.
import { createHash } from "node:crypto";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";
const source = "node_modules/pyodide";
const target = "public/python";
await mkdir(target, { recursive: true });
for (const file of [
  "pyodide.mjs",
  "pyodide.asm.mjs",
  "pyodide.asm.wasm",
  "pyodide-lock.json",
  "python_stdlib.zip",
]) {
  const bytes = await readFile(join(source, file));
  const path = join(target, file);
  const current = await readFile(path).catch((error) => {
    if (error.code !== "ENOENT") throw error;
  });
  if (!current?.equals(bytes)) await writeFile(path, bytes);
}
const metadata = async (file) => JSON.parse(await readFile(join(source, file), "utf8"));
const { version } = await metadata("package.json");
const {
  packages: { numpy },
} = await metadata("pyodide-lock.json");
const wheel = join(target, numpy.file_name);
const verified = (bytes) => createHash("sha256").update(bytes).digest("hex") === numpy.sha256;
const existing = await readFile(wheel).catch((error) => {
  if (error.code !== "ENOENT") throw error;
});
if (!existing || !verified(existing)) {
  const response = await fetch(
    "https://cdn.jsdelivr.net/pyodide/v" + version + "/full/" + numpy.file_name,
  );
  if (!response.ok) throw Error("NumPy download failed: " + response.status);
  const bytes = Buffer.from(await response.arrayBuffer());
  if (!verified(bytes)) throw Error("NumPy wheel did not match the pinned runtime lock");
  await writeFile(wheel, bytes);
}
