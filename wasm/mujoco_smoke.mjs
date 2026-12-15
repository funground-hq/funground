// Loads the MuJoCo Pyodide wheel under Node and runs bench.py in it.
//     node wasm/mujoco_smoke.mjs PYODIDE_DIR WHEEL wasm/mujoco_bench.py [extract]
// Default: pyodide.loadPackage(wheel) - the way a page would install it; it loads the wheel's shared libraries
// (libmujoco.so.4.1.0) before any extension module asks for them. "extract" instead unzips into site-packages and
// relies on mujoco/__init__.py to preload libmujoco (patch 0002).
import { readFileSync } from "node:fs";
import { basename, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
const [pyodideDir, wheel, bench, mode] = process.argv.slice(2);
const { loadPyodide } = await import(pathToFileURL(join(pyodideDir, "pyodide.mjs")).href);
const t0 = performance.now();
const py = await loadPyodide({ indexURL: pyodideDir });
const t1 = performance.now();
await py.loadPackage(["numpy"], { messageCallback: () => {} });
const t2 = performance.now();
if (mode === "extract") {
  py.FS.writeFile("/tmp/" + basename(wheel), readFileSync(wheel));
  py.runPython(`import zipfile, site; zipfile.ZipFile("/tmp/${basename(wheel)}").extractall(site.getsitepackages()[0])`);
} else {
  await py.loadPackage(resolve(wheel), { messageCallback: () => {} });
}
const t3 = performance.now();
let out = "";
py.setStdout({ batched: (s) => { out += s + "\n"; } });
try { py.runPython(readFileSync(bench, "utf8")); }
catch (e) { console.error("PYERR", String(e.message || e).slice(-4000)); console.error(out); process.exit(1); }
const res = JSON.parse(out.trim().split("\n").pop());
res.mode = mode || "loadPackage";
res.wasm_heap_mb = Math.round(py._module.HEAP8.length / 2 ** 20);   // linear memory after the run (grows, never shrinks)
res.node_rss_mb = Math.round(process.memoryUsage().rss / 2 ** 20);
res.pyodide_boot_ms = Math.round(t1 - t0); res.numpy_ms = Math.round(t2 - t1); res.wheel_install_ms = Math.round(t3 - t2);
console.log(JSON.stringify(res));
