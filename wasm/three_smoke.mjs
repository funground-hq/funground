// FP-33: the 3D world in Pyodide under Node, against native Python on the same scene.
//     node wasm/three_smoke.mjs PYODIDE_DIR MUJOCO_WHEEL PACKAGE_DIR
// Loads numpy and the MuJoCo wheel, copies the package (no FunGround, no Box2D), runs wasm/three_scene.py, and
// checks its state_hash against `python wasm/three_scene.py` ($PYTHON, default python3).
import { execFileSync } from "node:child_process";
import { readFileSync, readdirSync, statSync } from "node:fs";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [pyodideDir, wheel, packageDir] = process.argv.slice(2);
const scene = join(packageDir, "wasm", "three_scene.py");
const native = JSON.parse(execFileSync(process.env.PYTHON ?? "python3", [scene], { encoding: "utf8" })
  .trim().split("\n").pop());

const { loadPyodide } = await import(pathToFileURL(join(pyodideDir, "pyodide.mjs")).href);
const t0 = performance.now();
const py = await loadPyodide({ indexURL: pyodideDir });
const t1 = performance.now();
await py.loadPackage(["numpy", resolve(wheel)], { messageCallback: () => {} });
const t2 = performance.now();

function copy(from, to) {                       // the package's .py files, every subpackage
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
try {
  py.runPython(readFileSync(scene, "utf8"));
} catch (e) {
  console.error(String(e.message || e).slice(-3000));
  process.exit(1);
}
const t3 = performance.now();
const browser = JSON.parse(out.trim().split("\n").pop());
const loaded = py.runPython("import sys; sorted(m for m in ('funground', 'box2d', 'pygame') if m in sys.modules)").toJs();

const result = {
  native, pyodide: browser,
  same_state_hash: browser.state_hash === native.state_hash,
  same_cup: browser.cup_state_hash === native.cup_state_hash && browser.cup_pieces === native.cup_pieces &&
            browser.cup_ball_in,
  same_churn: browser.churn_state_hash === native.churn_state_hash,
  unwanted_modules: loaded,
  boot_ms: Math.round(t1 - t0), numpy_and_mujoco_ms: Math.round(t2 - t1), scene_ms: Math.round(t3 - t2),
};
console.log(JSON.stringify(result, null, 1));
const ok = result.same_state_hash && result.same_cup && result.same_churn && loaded.length === 0;
console.log(ok ? "3D in Pyodide: passed" : "3D in Pyodide: FAILED");
process.exit(ok ? 0 : 1);
