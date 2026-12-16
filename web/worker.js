// The physics side of the browser demo (DD-002, ADR-0023): Pyodide in a Web Worker.
//
// page -> worker  {type: "start", pyodide, wheel, package, sketch, options}   URLs; options: the page's query
//                                                                             string, as sketch.options
//                 {type: "tick", seconds}                             one at a time: the page waits for the reply
// worker -> page  {type: "status", text}
//                 {type: "ready", timings}
//                 {type: "messages", json, stepMs, steps, wireMs}    json: the wire messages, one JSON string;
//                                                                     steps: physics steps in this tick
//                 {type: "error", text}
let py = null;
let tick = null;

async function start({ pyodide, wheel, package: packageURL, sketch, options = {} }) {
  const t0 = performance.now();
  const status = (text) => postMessage({ type: "status", text });
  status("starting Python…");
  const { loadPyodide } = await import(new URL("pyodide.mjs", pyodide).href);
  py = await loadPyodide({ indexURL: pyodide });
  const t1 = performance.now();
  status("loading numpy and MuJoCo…");
  await py.loadPackage(["numpy", wheel], { messageCallback: () => {} });
  const t2 = performance.now();
  status("loading funground_physics…");
  const [zip, source] = await Promise.all([fetch(packageURL), fetch(sketch)]);
  if (!zip.ok || !source.ok) throw new Error(`could not fetch ${zip.ok ? sketch : packageURL}`);
  py.unpackArchive(await zip.arrayBuffer(), "zip", { extractDir: "/home/pyodide" });
  py.FS.writeFile("/home/pyodide/sketch.py", await source.text());
  py.globals.set("page_options", JSON.stringify(options));
  py.runPython(`
import json, sys, time
sys.path.insert(0, "/home/pyodide")
import sketch
sketch.options = json.loads(page_options)
from funground_physics.three import WireSender
world = sketch.setup()
sender = WireSender()

def tick(seconds):
    t, steps = time.perf_counter(), world.steps
    sketch.update(world, seconds) if hasattr(sketch, "update") else world.update(seconds)
    t1 = time.perf_counter()
    text = json.dumps(sender.messages(world))
    return text, (t1 - t) * 1000, world.steps - steps, (time.perf_counter() - t1) * 1000
`);
  tick = py.globals.get("tick");
  const t3 = performance.now();
  postMessage({ type: "ready", timings: { pythonMs: Math.round(t1 - t0), packagesMs: Math.round(t2 - t1),
                                          sketchMs: Math.round(t3 - t2), totalMs: Math.round(t3 - t0) } });
}

onmessage = async ({ data }) => {
  try {
    if (data.type === "start") await start(data);
    else if (data.type === "tick") {
      const result = tick(Math.min(Math.max(data.seconds, 0), 0.1));   // a long pause is not a long fall
      const [json, stepMs, steps, wireMs] = result.toJs();
      result.destroy();
      postMessage({ type: "messages", json, stepMs, steps, wireMs });
    }
  } catch (error) {
    postMessage({ type: "error", text: String(error.message || error) });
  }
};
