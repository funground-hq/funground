// Loads the Box2D WebAssembly wheel in Pyodide under Node, then runs funground_physics on it.
//     node wasm/smoke.mjs PYODIDE_DIR WHEEL PACKAGE_DIR
// funground itself is not loaded here (in the browser it needs the Cairo wheels of funground-cairo-wasm): a stand-in
// module records the drawing calls instead, so this checks the physics and the adapter, not funground's renderer.
import { readFileSync, readdirSync } from "node:fs";
import { basename, join } from "node:path";
import { pathToFileURL } from "node:url";

const [pyodideDir, wheel, packageDir] = process.argv.slice(2);
const { loadPyodide } = await import(pathToFileURL(join(pyodideDir, "pyodide.mjs")).href);

const started = performance.now();
const py = await loadPyodide({ indexURL: pyodideDir });
const booted = performance.now();
await py.loadPackage(["cffi"], { messageCallback: () => {} });     // box2d-python calls C through cffi
py.FS.writeFile("/tmp/" + basename(wheel), readFileSync(wheel));
py.FS.mkdirTree("/home/pyodide/funground_physics");
for (const name of readdirSync(join(packageDir, "funground_physics")).filter((n) => n.endsWith(".py"))) {
  py.FS.writeFile("/home/pyodide/funground_physics/" + name, readFileSync(join(packageDir, "funground_physics", name)));
}
const loaded = performance.now();

const result = await py.runPythonAsync(`
import sys, time, types, zipfile, site
zipfile.ZipFile("/tmp/${basename(wheel)}").extractall(site.getsitepackages()[0])

calls = []
stand_in = types.ModuleType("funground")             # records what world.draw() asks funground for
stand_in.delta_time = 1 / 60
for name in ("push", "pop", "translate", "rotate", "fill", "no_fill", "stroke", "no_stroke", "circle", "rect", "line"):
    setattr(stand_in, name, lambda *a, _n=name: calls.append(_n))
sys.modules["funground"] = stand_in
sys.path.insert(0, "/home/pyodide")

import box2d
from funground_physics import World

world = World(gravity=9.8, scale=50)
world.walls(600, 400)
balls = [world.ball(40 + i * 25, 60 + (i % 5) * 20, 20, bounce=0.6) for i in range(20)]
met = 0
t = time.perf_counter()
for _ in range(600):                                  # ten simulated seconds
    world.update()
    met += len(world.touches())
ms_per_step = (time.perf_counter() - t) * 1000 / 600
world.draw()
settled = all(370 - b.y < 30 for b in balls)          # everything has fallen to the floor
{"box2d": box2d.__version__, "threads": box2d.HAS_THREADS, "time": round(world.time, 3), "touches": met,
 "settled": settled, "ms_per_step": round(ms_per_step, 3), "circles_drawn": calls.count("circle"),
 "hash": str(world.state_hash())}
`);
const out = result.toJs({ dict_converter: Object.fromEntries });
out.boot_ms = Math.round(booted - started);
out.load_ms = Math.round(loaded - booted);
console.log(JSON.stringify(out, (k, v) => (typeof v === "bigint" ? v.toString() : v)));
if (!out.settled || out.touches === 0 || out.circles_drawn !== 20) process.exit(1);
