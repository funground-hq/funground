# The engines in the browser (WebAssembly)

funground runs in the browser on **Pyodide**: CPython compiled to WebAssembly (WASM, the browser's portable
machine code), running in a Web Worker (a background thread of the page). Pure-Python packages load as they
are. Packages with C code, like the physics engines, must be **compiled for Pyodide** into a special wheel
(tag `pyemscripten_<abi>_wasm32`) by **Emscripten** (the C/C++-to-WASM compiler) driven by **pyodide-build**.

```
 PyPI source release (sdist)                    funground-cairo-wasm's toolchain (unchanged)
 box2d_python-3.2.0rc1.tar.gz ──sha256 check──► emsdk 5.0.3 + pyodide-build 0.39.1 + xbuildenv 314.0.7
                                                         │  pyodide build
                                                         ▼
                        dist/box2d_python-3.2.0rc1-cp314-cp314-pyemscripten_2026_0_wasm32.whl (424 KB)
                                                         │
                         ┌───────────────────────────────┴──────────────────────────┐
                         ▼                                                          ▼
          wasm/smoke.mjs (Node + Pyodide)                       funground-web runner (Play page),
          checks physics + adapter                              loaded on demand when a sketch imports it
```

## 1. Versions

All pinned in `wasm/versions.env`; the Pyodide numbers must match funground-cairo-wasm's
`scripts/versions.env`, because every compiled wheel in one page must share Pyodide's ABI (the binary
interface: how compiled code calls Python).

| Setting | Value |
|---|---|
| `PYODIDE_VERSION` | 314.0.7 (Python 3.14) |
| `PYODIDE_ABI` | 2026_0 (wheel tag `pyemscripten_2026_0_wasm32`) |
| `EMSCRIPTEN_VERSION` | 5.0.3 |
| `PYODIDE_BUILD_VERSION` | 0.39.1 |
| `BOX2D_PYTHON_VERSION` | 3.2.0rc1 |
| `BOX2D_PYTHON_SHA256` | `a9e1063f62532d2dac809c5713c3521b13377e5c822e56501d89425e2a3aec8c` |

## 2. Building Box2D

1. Set up funground-cairo-wasm's toolchain with its `scripts/setup_toolchain.sh` (emsdk, a Python 3.14 venv with
   pyodide-build, and the cross-build environment *xbuildenv*: Pyodide's headers and libraries to compile
   against).
2. Run, with the same folders:

   ```bash
   EMSDK_DIR=... VENV_DIR=... PYODIDE_XBUILDENV_PATH=... WORK=build wasm/build_box2d.sh
   ```

   The script downloads the sdist (once), **checks its sha256**, unpacks it, activates emsdk, refuses to continue
   unless the xbuildenv's ABI is `2026_0`, and runs `pyodide build` into `dist/`.

Box2D is plain C with no other libraries, so **no patches** are needed. The build takes about 14 s and is
reproducible (two builds gave the same 424,327-byte wheel).

## 3. Checking it

```bash
node wasm/smoke.mjs PYODIDE_DIR dist/box2d_python-3.2.0rc1-cp314-cp314-pyemscripten_2026_0_wasm32.whl .
```

(See [testing.md](testing.md) for what it runs.) Results:

| Measured | Result |
|---|---|
| Wheel size | 424 KB (the engine `.so` is 508 KB unpacked) |
| Extra Pyodide package | `cffi` (in Pyodide's distribution) |
| Threads | none (`HAS_THREADS` is False): no cross-origin isolation needed |
| 20 balls, 10 s | settled; 96 touches; 20 circles drawn |
| Step time | **0.034 ms** in WASM vs 0.008 ms native (≈ 4× slower, still far under a frame) |
| `state_hash`, native Linux x64 vs WASM | **identical**: bit-for-bit the same simulation (16019189512025169265 with the prototype; 7948960214205891689 with the current code) |
| Learning layer in Pyodide | CEM learns `Balance` to a perfect 500 in 8.4 s (about 2.5× native) |
| Step time, current code | 0.047 ms in WASM |
| Boot / load | Pyodide ≈ 2 s; cffi + wheel 0.2–0.3 s (Node, warm disk) |

The identical hash means a sketch shared from a computer behaves the same in the browser. It should still be
confirmed on Windows and macOS arm64 before it is promised.

## 4. Not yet checked

- The wheel inside funground-web's real runner, with real funground (the smoke test uses a stand-in).
- A real browser, cold cache, and a mid-range phone.
- The `three` subpackage in Pyodide as a whole (it needs numpy, which Pyodide ships, and MuJoCo: below).
  `learn` is now checked by the smoke test.

**Found by the smoke test: Box2D's 128-world limit.** Box2D v3 keeps at most 128 worlds alive, and the 129th
comes back already invalid, without an error. A learner resets a world every episode; the old worlds refer to
their bodies and back, so only Python's cycle collector frees them, and in Pyodide it had not run in time:
the CEM run died with `DestroyedError` after 128 episodes. Now `World.close()` frees a world at once,
`Environment.reset()` closes the last episode's world, and the engine runs the collector and retries before
raising a clear error.

## 5. 3D: MuJoCo

MuJoCo has no Pyodide wheel. There were two routes:

1. **Build `mujoco-core` for Pyodide**: its C library and pybind11 bindings. This is the Box2D path, but
   harder.
2. **Use MuJoCo's official JavaScript/WASM build** (`@mujoco/mujoco`, about 1.25 MB Brotli). It would load
   into the same Web Worker as Pyodide and be called through Pyodide's JS bridge. Only `three/_mujoco.py`
   would change.

**Route 1 works. The spike's verdict is go.** The full report is in
[mujoco_pyodide_spike.md](mujoco_pyodide_spike.md). The build script is `wasm/build_mujoco.sh` (about 10
minutes on 4 cores); its patches are in `wasm/patches/mujoco/`; its checks are `wasm/mujoco_smoke.mjs`,
`wasm/mujoco_bench.py` and `wasm/mujoco_upstream_tests.mjs`.

| Measured (Node 22) | Pyodide | Native |
|---|---|---|
| Results (a falling ball; a 20-body scene with 50 contacts; MjSpec models) | **bit-identical to native** | |
| Wheel | 3.67 MB (2.36 MB slimmed); all its WebAssembly ≈ 1.65 MB Brotli | |
| `import mujoco` | 0.8–1.2 s | 0.1–0.2 s |
| `mj_step`, 20 bodies, Python loop | 0.085–0.15 ms | 0.03–0.05 ms |
| MuJoCo's own tests | 392 / 432 pass | all pass |

The failures have two causes. There are no threads, so the default `nthread=0` ("all CPUs") fails;
`nthread=1` works. And the first-party plugins are not built. The spike also found and fixed a real 32-bit
bug: `(size_t)1 << 60` in `mju_writeNumBytes` turned every "insufficient arena memory" error into a crash of
the interpreter. It is worth reporting to MuJoCo upstream.

**Reproducible and slim (FP-24).** `wasm/versions.env` pins the source archive's SHA-256, and the build script
refuses any other archive. `SLIM=1 wasm/build_mujoco.sh` also writes a slim copy, made by
`wasm/slim_wheel.py`: it drops the documentation, C headers, test data and test modules, and rewrites the
wheel's RECORD. The slim copy is 2.58 MB instead of 3.67 MB, and `mujoco_smoke.mjs` gives the same results
from it: the same `qpos`, the same contact hash.

**The package's own 3D world in Pyodide (FP-33).** `wasm/three_smoke.mjs` loads numpy and the slim MuJoCo
wheel, copies `funground_physics` in, and runs `wasm/three_scene.py`: 20 bodies fall on a floor for 300 steps.
The same file runs natively, and the two `state_hash`es must be equal. They are: `c79e9b5e4827f6b0` from
x86_64 Python 3.13 and from wasm32 Python 3.14 (`d80da3a37621a342` since ADR-0027 changed how rotations are
computed). Since Sprint 5 it also checks a ball in a cup (FP-40) and bodies added and removed (FP-61). That last
check found that `math.cos` differs in the last bit between glibc and musl: see ADR-0027. Neither FunGround nor Box2D is loaded (ADR-0024): the package's
top-level 2D names now load when first used, so a 3D-only page does not download Box2D and cffi.

| Measured (Node 22, this scene) | Pyodide | Native |
|---|---|---|
| Pyodide start | 1.7–1.9 s | |
| numpy + the MuJoCo wheel | 0.67 s | |
| `world.step()` (8 substeps, 20 bodies) | 1.57 ms | 0.39–0.53 ms |
| one frame as wire messages | 0.16–0.23 ms | 0.33–0.49 ms |
| one frame message | 3679 bytes | 3679 bytes |
| the first messages (4 meshes and a frame) | 52974 bytes | |

The hash is printed as hex text: it is a 64-bit number, and JavaScript's `JSON.parse` rounds integers above
2⁵³, which made an early version of the check compare rounded numbers.

**A phone budget (FP-41).** `tools/phone_budget.mjs` opens the demo at a phone's size (390 × 844, 2×
pixels) with `web/budget_world.py`: N shapes in a resting pile, which keeps every contact busy. It measures each
side on its own, because a single "frames per second" figure misleads here:

- Chromium's CPU throttle (`Emulation.setCPUThrottlingRate`) slows the **page** but not the **Web Worker**:
  the physics time did not change at 4×. So the worker's phone cost is *estimated* as 4× this machine. That is
  Chromium's own preset for a mid-tier phone.
- Headless Chromium draws with a software GPU (SwiftShader), which caps the frame rate at 6–15 fps at this size.
  A phone's GPU draws a few dozen meshes easily. Frame rates here are not a phone's.
- A slow frame makes the next tick run several physics steps, so the time is counted **per physics step**.

| bodies | worker, here: a physics step + a frame's messages | worker, est. mid-range phone (4×) | page, 4× throttled: decode + draw calls | fits a 60 Hz frame (16.7 ms) on a phone? |
|---|---|---|---|---|
| 10 | 1.1 + 0.95 = 2.1 ms | ≈ 8 ms | 3.4 ms | yes |
| 30 | 2.5 + 1.6 = 4.1 ms | ≈ 16 ms | 4.6 ms | only just: no headroom |
| 60 | 5.4 + 2.2 = 7.6 ms | ≈ 30 ms | 7.0 ms | no: about 30 fps |
| 90 | 8.7 + 3.0 = 11.7 ms | ≈ 47 ms | 10.9 ms | no: about 20 fps |

After FP-63 (Sprint 5) built the messages from arrays, the same run gives:

| bodies | worker, here: a physics step + a frame's messages | worker, est. mid-range phone (4×) | fits a 60 Hz frame on a phone? |
|---|---|---|---|
| 10 | 1.0 + 0.74 = 1.7 ms | ≈ 7 ms | yes |
| 30 | 2.2 + 0.72 = 2.9 ms | ≈ 12 ms | yes, with headroom |
| 60 | 5.7 + 0.85 = 6.5 ms | ≈ 26 ms | no: about 35 fps |
| 90 | 8.1 + 0.88 = 9.0 ms | ≈ 36 ms | no: about 25 fps |

**Budget:** on a mid-range phone, **up to 30 moving bodies** for a smooth 60 fps (20 before FP-63), **up to
40** at 30 fps.
Above 60 bodies, desktop only. When the worker falls behind, the world slows down rather than stuttering:
`update()` runs at most 8 steps a frame (ADR-0003).

**Levers**, measured natively:
- `World(substeps=4)` makes a step about 30 % cheaper (0.96 → 0.67 ms for 30 bodies), with stiffer contacts
  being a little less stable.
- The frame's messages cost 1–3 ms in WebAssembly, a third of the budget, while they were built per
  instance in Python. Built from arrays (FP-63), they cost 0.7–0.9 ms for 10–90 bodies.
- Adding or removing a body rebuilds the model (FP-61).

Still to do:
- measure on a real phone (FP-62); the 4× factor is an estimate
- build the plugins in statically
- default `nthread` to 1 in the browser
- build in CI

## In short

- Box2D builds for Pyodide 314 with funground-cairo-wasm's toolchain, no patches, 14 s, 424 KB.
- It runs 4× slower than native but bit-identical; still microseconds per step.
- MuJoCo builds for Pyodide too: bit-identical results at about half to a third of native speed, ≈ 1.65 MB
  Brotli. Remaining: real browsers, phones, size, CI.
- The package's 3D world runs in Pyodide unchanged and bit-identical to native: 1.6 ms a step for 20 bodies.
- Phone budget (estimated): up to 30 moving bodies at 60 fps, up to 40 at 30 fps.
