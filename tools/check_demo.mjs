// FP-34: open web/demo.html in headless Chromium; Python in a worker runs the world and three.js draws it.
//   node tools/check_demo.mjs [--screenshot OUT.png] [--seconds 5]
// Needs PYODIDE_DIR (an unpacked Pyodide distribution), MUJOCO_WHEEL (the MuJoCo Pyodide wheel) and
// web/node_modules. Checks that the shapes move between two pictures and records the frame rate.
import path from "node:path";
import { argument, startBrowser, startServer } from "./web_check.mjs";

const pyodideDir = process.env.PYODIDE_DIR, wheel = process.env.MUJOCO_WHEEL;
if (!pyodideDir || !wheel) { console.error("set PYODIDE_DIR and MUJOCO_WHEEL"); process.exit(2); }
const seconds = Number(argument("--seconds", 5));
const server = await startServer([`/pyodide/=${pyodideDir}`, `/wheels/=${path.dirname(path.resolve(wheel))}`]);
const browser = await startBrowser();
let ok = false;
try {
  const page = await browser.newPage({ viewport: { width: 800, height: 500 } });
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  const opened = Date.now();
  await page.goto(`${server.url}web/demo.html?check=1&wheel=/wheels/${path.basename(wheel)}`);
  await page.waitForFunction(() => window.demo.error || (window.demo.ready && window.demo.frames > 5), null,
                             { timeout: 120000 });
  const firstFrameMs = Date.now() - opened;
  const before = await page.evaluate(() => window.demo.snapshot());
  const framesBefore = await page.evaluate(() => window.demo.frames);
  await page.waitForTimeout(seconds * 1000);
  const after = await page.evaluate(() => window.demo.snapshot());
  const demo = await page.evaluate(() => ({ ...window.demo, snapshot: undefined }));
  const shot = argument("--screenshot");
  if (shot) await page.screenshot({ path: shot });
  let changed = 0;
  for (let i = 0; i < before.length; i += 4) {
    const d = Math.abs(before[i] - after[i]) + Math.abs(before[i + 1] - after[i + 1]) + Math.abs(before[i + 2] - after[i + 2]);
    if (d > 30) changed++;
  }
  const result = {
    error: demo.error, timings: demo.timings, first_frame_ms: firstFrameMs,
    frames_per_second: +((demo.frames - framesBefore) / seconds).toFixed(1),
    step_ms: +demo.stepMs.toFixed(2), worst_step_ms_last_second: +demo.worstStepMs.toFixed(1), wire_ms: +demo.wireMs.toFixed(2),
    pixels_changed: `${(100 * changed / (before.length / 4)).toFixed(1)}%`,
  };
  console.log(JSON.stringify(result, null, 1));
  if (errors.length) console.log("page errors:", errors);
  ok = !demo.error && errors.length === 0 && changed > before.length / 4 * 0.01 && result.frames_per_second > 0;
} finally {
  await browser.close();
  server.stop();
}
console.log(ok ? "demo check: passed" : "demo check: FAILED");
process.exit(ok ? 0 : 1);
