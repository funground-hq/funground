// Runs MuJoCo's own Python test files (shipped in the wheel) inside Pyodide under Node.
//     node wasm/mujoco_upstream_tests.mjs PYODIDE_DIR WHEEL DEPS_DIR test_module...
// DEPS_DIR holds pure-Python wheels the tests import: absl-py, etils, typing_extensions, zipp, importlib_resources
// (pip download --no-deps --only-binary :all: ...). STREAM=1 prints each test id as it starts (finds crashes);
// PYTEST_ARGS_JSON adds pytest arguments, e.g. '["--tb=line"]'.
import { readFileSync, readdirSync } from "node:fs";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
const [pyodideDir, wheel, depsDir, ...mods] = process.argv.slice(2);
const { loadPyodide } = await import(pathToFileURL(join(pyodideDir, "pyodide.mjs")).href);
const py = await loadPyodide({ indexURL: pyodideDir, env: { SHOWIDS: process.env.STREAM || "" } });
await py.loadPackage(["numpy", "pytest"], { messageCallback: () => {} });
await py.loadPackage(resolve(wheel), { messageCallback: () => {} });
for (const f of readdirSync(depsDir).filter((n) => n.endsWith(".whl"))) {
  py.FS.writeFile("/tmp/" + f, readFileSync(join(depsDir, f)));
  py.runPython(`import zipfile, site; zipfile.ZipFile("/tmp/${f}").extractall(site.getsitepackages()[0])`);
}
let out = "";
py.setStdout({ batched: (s) => { out += s + "\n"; if (process.env.STREAM) console.log(s); } });
py.setStderr({ batched: (s) => { out += s + "\n"; } });
const code = `
import sys, pytest, mujoco, os
class _Show:
    def pytest_runtest_logstart(self, nodeid, location):
        if os.environ.get("SHOWIDS"): print("START", nodeid, flush=True)
d = os.path.dirname(mujoco.__file__)
rc = pytest.main(plugins=[_Show()], args=["-q", "-p", "no:cacheprovider", "-x" if False else "-rfE", *${JSON.stringify(JSON.parse(process.env.PYTEST_ARGS_JSON||"[]"))}, *[os.path.join(d, m + ".py") for m in ${JSON.stringify(mods)}]])
rc
`;
let rc;
try { rc = py.runPython(code); } catch (e) { out += String(e.message || e).slice(-3000); rc = -1; }
console.log(out.split("\n").slice(-80).join("\n"));
console.log("pytest rc", rc);
