// FP-41: how many bodies can a phone take? Runs web/demo.html with web/budget_world.py in headless Chromium at a
// phone's viewport, with the CPU slowed by --throttle (default 4, Chromium's "low-end mobile"), for each body count.
//   PYODIDE_DIR=... MUJOCO_WHEEL=... node tools/phone_budget.mjs [--bodies 10,30,60] [--throttle 4] [--seconds 6]
import path from "node:path";
import { argument, startBrowser, startServer } from "./web_check.mjs";

const pyodideDir = process.env.PYODIDE_DIR, wheel = process.env.MUJOCO_WHEEL;
if (!pyodideDir || !wheel) { console.error("set PYODIDE_DIR and MUJOCO_WHEEL"); process.exit(2); }
const counts = argument("--bodies", "10,30,60").split(",").map(Number);
const throttle = Number(argument("--throttle", 4));
const seconds = Number(argument("--seconds", 6));
const server = await startServer([`/pyodide/=${pyodideDir}`, `/wheels/=${path.dirname(path.resolve(wheel))}`]);
const browser = await startBrowser();
const rows = [];
try {
  for (const bodies of counts) {
    for (const rate of [1, throttle]) {
      const context = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2,
                                                 isMobile: true, hasTouch: true });
      const page = await context.newPage();
      const cdp = await context.newCDPSession(page);
      await cdp.send("Emulation.setCPUThrottlingRate", { rate });
      await page.goto(`${server.url}web/demo.html?sketch=budget_world.py&bodies=${bodies}` +
                      `&wheel=/wheels/${path.basename(wheel)}`);
      await page.waitForFunction(() => window.demo.error || (window.demo.ready && window.demo.frames > 10), null,
                                 { timeout: 300000 });
      await page.waitForTimeout(2000);                                   // let the pile settle
      const take = () => page.evaluate(() => ({ ...window.demo, snapshot: undefined }));
      const a = await take();
      await page.waitForTimeout(seconds * 1000);
      const d = await take();
      if (d.error) throw new Error(d.error);
      const frames = d.frames - a.frames;
      rows.push({ bodies, cpu_slowdown: rate, ready_s: +(d.timings.totalMs / 1000).toFixed(1),
                  fps: +(frames / seconds).toFixed(1),
                  ms_per_physics_step: +((d.physicsMs - a.physicsMs) / (d.steps - a.steps)).toFixed(2),
                  wire_ms: +d.wireMs.toFixed(2), page_ms_per_frame: +((d.pageMs - a.pageMs) / frames).toFixed(2) });
      console.log(JSON.stringify(rows.at(-1)));
      await context.close();
    }
  }
} finally {
  await browser.close();
  server.stop();
}
console.log("\n| bodies | page CPU slowdown | frames/s (software GPU) | worker: ms a physics step | worker: ms a frame's messages | page: ms a frame |\n|---|---|---|---|---|---|");
for (const r of rows) console.log(`| ${r.bodies} | ${r.cpu_slowdown}× | ${r.fps} | ${r.ms_per_physics_step} | ${r.wire_ms} | ${r.page_ms_per_frame} |`);
