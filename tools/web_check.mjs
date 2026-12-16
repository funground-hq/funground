// Shared by the browser checks: start tools/serve_web.py on a free port and a headless Chromium.
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
// Playwright from web/node_modules if installed there, else the one on the machine.
function playwright() {
  for (const from of [path.join(ROOT, "web", "package.json"), import.meta.url]) {
    try { return createRequire(from)("playwright"); } catch { /* try the next */ }
  }
  return require("playwright");
}

export async function startServer(mounts = [], python = process.env.PYTHON ?? "python3") {
  const args = [path.join(ROOT, "tools", "serve_web.py"), "--port", "0"];
  for (const m of mounts) args.push("--mount", m);
  const server = spawn(python, args, { env: { ...process.env, SERVE_WEB_QUIET: "1" },
                                       stdio: ["ignore", "pipe", "inherit"] });
  const url = await new Promise((resolve, reject) => {
    server.stdout.on("data", (d) => { const m = String(d).match(/(http:\/\/\S+)/); if (m) resolve(m[1]); });
    server.on("exit", (code) => reject(new Error(`serve_web.py exited with ${code}`)));
  });
  return { url, stop: () => server.kill() };
}

export async function startBrowser() {
  const { chromium } = playwright();
  // SwiftShader (software WebGL) so the check runs on machines without a GPU, such as CI.
  const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
  return browser;
}

export function argument(name, fallback) {
  const i = process.argv.indexOf(name);
  return i >= 0 ? process.argv[i + 1] : fallback;
}
