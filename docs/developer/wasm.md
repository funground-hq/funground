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
| `state_hash`, native Linux x64 vs WASM | **identical** (16019189512025169265): bit-for-bit the same simulation |
| Boot / load | Pyodide ≈ 2 s; cffi + wheel 0.2–0.3 s (Node, warm disk) |

The identical hash means a sketch shared from a computer behaves the same in the browser. It should still be
confirmed on Windows and macOS arm64 before it is promised.

## 4. Not yet checked

- The wheel inside funground-web's real runner, with real funground (the smoke test uses a stand-in).
- A real browser, cold cache, and a mid-range phone.
- The `learn` and `three` subpackages in Pyodide (`learn` is pure Python and should just work; `three` needs
  numpy, which Pyodide ships, and MuJoCo, below).

## 5. 3D: MuJoCo

MuJoCo has no Pyodide wheel. Two routes:

1. **Build `mujoco-core` for Pyodide** (C++ with pybind11 bindings): the same path as Box2D, harder.
2. **Use MuJoCo's official JavaScript/WASM build** (`@mujoco/mujoco`, ≈ 1.25 MB Brotli) loaded into the same
   Web Worker as Pyodide and called through Pyodide's JS bridge, synchronously. Only `three/_mujoco.py` would
   change (the provider boundary pays off here).

The spike that tried route 1 reports in **[mujoco_pyodide_spike.md](mujoco_pyodide_spike.md)**, with its
script `wasm/build_mujoco.sh` and patches in `wasm/patches/mujoco/`. Read that page for the current status;
this one will be updated when the outcome is settled.

## In short

- Box2D builds for Pyodide 314 with funground-cairo-wasm's toolchain, no patches, 14 s, 424 KB.
- It runs 4× slower than native but bit-identical; still microseconds per step.
- MuJoCo for the browser is a separate spike; see its page.
