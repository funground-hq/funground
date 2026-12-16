// Run one Python file in Pyodide under Node, with numpy, the MuJoCo wheel and the package; print its last line.
//     node wasm/run_py.mjs PYODIDE_DIR MUJOCO_WHEEL PACKAGE_DIR SCRIPT.py
import { readFileSync, readdirSync, statSync } from "node:fs";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [pyodideDir, wheel, packageDir, script] = process.argv.slice(2);
const { loadPyodide } = await import(pathToFileURL(join(pyodideDir, "pyodide.mjs")).href);
const py = await loadPyodide({ indexURL: pyodideDir });
await py.loadPackage(["numpy", resolve(wheel)], { messageCallback: () => {} });
function copy(from, to) {
  py.FS.mkdirTree(to);
  for (const name of readdirSync(from)) {
    const path = join(from, name);
    if (statSync(path).isDirectory()) { if (name !== "__pycache__") copy(path, `${to}/${name}`); }
    else if (name.endsWith(".py")) py.FS.writeFile(`${to}/${name}`, readFileSync(path));
  }
}
copy(join(packageDir, "funground_physics"), "/home/pyodide/funground_physics");
py.runPython("import sys; sys.path.insert(0, '/home/pyodide')");
let out = "";
py.setStdout({ batched: (s) => { out += s + "\n"; } });
try { py.runPython(readFileSync(script, "utf8")); }
catch (e) { console.error(String(e.message || e).slice(-3000)); process.exit(1); }
console.log(out.trim().split("\n").pop());
