// FP-32: draw a recorded stream with web/viewer.js in headless Chromium and check the pixels under known bodies.
//   node tools/check_viewer.mjs [--screenshot OUT.png]
// Needs web/node_modules (cd web && npm install) and web/check/stream.json (python tools/record_stream.py).
import { argument, startBrowser, startServer } from "./web_check.mjs";

const server = await startServer();
const browser = await startBrowser();
let ok = false;
try {
  const page = await browser.newPage({ viewport: { width: 800, height: 500 } });
  const errors = [];
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  await page.goto(`${server.url}web/viewer_check.html`);
  await page.waitForFunction(() => window.checkResult, null, { timeout: 30000 });
  const result = await page.evaluate(() => window.checkResult);
  const shot = argument("--screenshot");
  if (shot) await page.screenshot({ path: shot });
  console.log(JSON.stringify(result, null, 1));
  if (errors.length) console.log("page errors:", errors);
  ok = result.ok && errors.length === 0;
} finally {
  await browser.close();
  server.stop();
}
console.log(ok ? "viewer check: passed" : "viewer check: FAILED");
process.exit(ok ? 0 : 1);
