# Spike: the MuJoCo Python bindings in Pyodide

Date: 2026-12-15. Time-box: about two hours. Outcome: **it works.** The official MuJoCo Python bindings
(`mujoco-core` 4.1.0) build as a Pyodide 314.0.7 wheel, load in Pyodide under Node, and give results that are
**bit-for-bit identical** to the native Linux wheel. The same `import mujoco` code that runs on the desktop runs in
the browser's Python.

| | |
|---|---|
| Wheel | `mujoco_core-4.1.0-cp314-cp314-pyemscripten_2026_0_wasm32.whl`, 3.67 MB (2.36 MB without docs/tests/headers) |
| WebAssembly payload | 8.9 MB raw, 2.2 MB gzip, about 1.65 MB brotli (libmujoco alone: 4.4 MB / 1.3 MB / 1.0 MB) |
| `import mujoco` | 0.8 to 1.2 s in Pyodide (native: 0.1 to 0.2 s) |
| `mj_step`, 20 free bodies, stepped in C (`nstep=2000`) | 0.08 ms warm (native 0.042 ms): about 2x native |
| `mj_step` from a Python loop, same scene | 0.085 to 0.15 ms (native 0.031 to 0.052 ms): about 3x native |
| Results vs native | identical to the last bit (falling ball, MjSpec model, 20-body scene hash) |
| MuJoCo's own test files | 392 of 432 pass; every failure is a missing thread or a missing first-party plugin (below) |
| Go / no-go | **Go**, with about 2 to 3 days to make it a shipped artefact |

## What was built

```
MuJoCo C 4.1.0 (git tag)  --emcmake, patch 0001-->  libmujoco.a (+ ccd, qhull, tinyxml2, tinyobjloader, miniz)
        --emcc -sSIDE_MODULE=1 --whole-archive-->  libmujoco.so.4.1.0   (one Emscripten side module)
mujoco-core 4.1.0 sdist  --patch 0002, pyodide build-->  nine pybind11 extension modules, each NEEDing
        libmujoco.so.4.1.0, found through an rpath of $ORIGIN; setup.py copies libmujoco into the wheel.
```

The structure mirrors the native wheel (one shared `libmujoco` and thin extension modules), not "link MuJoCo
statically into every module". That matters for two reasons: size (MuJoCo would be copied nine times) and
correctness (MuJoCo has global state, such as the error handler and the plugin table, that must be shared by all
modules).

Not built: `_simulate` (the GLFW viewer), `_render` (OpenGL `mjr_*`; MuJoCo's own CMake skips the classic renderer
for Emscripten), Studio, USD, and the first-party plugin libraries (actuator, sensor, sdf). FunGround draws the scene
itself from `MjData` (`geom_xpos`, `geom_xmat`), so the OpenGL renderer is not wanted in the browser anyway.

## Reproducing it

Toolchain: the one funground-cairo-wasm sets up (emsdk 5.0.3, a Python 3.14 venv with pyodide-build 0.39.1, the
Pyodide 314.0.7 xbuildenv); the same as `wasm/build_box2d.sh`.

```bash
EMSDK_DIR=/home/user/wasm/emsdk VENV_DIR=/home/user/wasm/venv314 PYODIDE_XBUILDENV_PATH=/home/user/wasm/xbuildenv \
WORK=/tmp/mujoco-work DIST=/tmp/mujoco-dist  wasm/build_mujoco.sh          # about 10 minutes on 4 cores

node wasm/mujoco_smoke.mjs PYODIDE_DIR /tmp/mujoco-dist/mujoco_core-4.1.0-cp314-cp314-pyemscripten_2026_0_wasm32.whl \
     wasm/mujoco_bench.py            # add "extract" to unzip into site-packages instead of pyodide.loadPackage
node wasm/mujoco_upstream_tests.mjs PYODIDE_DIR WHEEL DEPS_DIR bindings_test specs_test rollout_test batch_test
```

`build_mujoco.sh` was run end to end from a clean work directory and its wheel is the one measured here. It needs
github.com (MuJoCo, abseil, pybind11, qhull, ...), gitlab.com (Eigen) and PyPI. The sdist it fetched had sha256
`5be81b551dbc497ef570cdf59595838a34ed4ab475544ac9578017fe49023f7c`; pin it (as `build_box2d.sh` pins box2d) before
this goes into CI. The native comparison is `pip install mujoco-core==4.1.0` in a Python 3.13 venv running the same
`mujoco_bench.py`.

The steps, by hand:

1. `git clone --depth 1 --branch 4.1.0 https://github.com/google-deepmind/mujoco`, apply
   `wasm/patches/mujoco/0001-mujoco-c-pyodide-mode.patch`.
2. `emcmake cmake -DMUJOCO_PYODIDE=ON -DMUJOCO_ENABLE_AVX=OFF -DMUJOCO_ENABLE_AVX_INTRINSICS=OFF
   -DBUILD_SHARED_LIBS=OFF -DCMAKE_POSITION_INDEPENDENT_CODE=ON -DCMAKE_C_FLAGS/CXX_FLAGS="-O2 -g0 -fPIC
   -fwasm-exceptions -sSUPPORT_LONGJMP=wasm"`, then `cmake --build . --target mujoco`. Only the `mujoco` target:
   MuJoCo's dependencies come along as static libraries.
3. `emcc <same flags> -sSIDE_MODULE=1 -o libmujoco.so.4.1.0 -Wl,--whole-archive libmujoco.a -Wl,--no-whole-archive
   libccd.a libqhullstatic_r.a libtinyxml2.a libtinyobjloader.a libminiz.a`. `--whole-archive` keeps the OBJ/STL/gmsh
   mesh decoders, which register themselves from static constructors and would otherwise be dropped.
   (Checkpoint: `ctypes.CDLL(...).mj_versionString()` in Pyodide returns `4.1.0`.)
4. Unpack the mujoco-core sdist, apply `0002-mujoco-core-bindings-pyodide.patch`, set `MUJOCO_PYODIDE=1`,
   `MUJOCO_PATH`, `MUJOCO_PLUGIN_PATH` (an empty folder), `SETUPTOOLS_EXT_SUFFIX` and `MUJOCO_CMAKE_ARGS` as in the
   script, and run `pyodide build`. pyodide-build retags the wheel `pyemscripten_2026_0_wasm32` itself.

## Every patch, and why

### 0001-mujoco-c-pyodide-mode.patch (MuJoCo C)

* **`MUJOCO_PYODIDE` option** in the top `CMakeLists.txt`. MuJoCo's Emscripten branch is written for its own
  JavaScript bindings: it appends `-fexceptions` (JavaScript-style exceptions) and, by default, `-pthread`, and it
  adds the `wasm/` directory (embind bindings). A Pyodide side module must use wasm exceptions and wasm SJLJ and no
  threads, like the Pyodide interpreter it is loaded into. The option skips that block and the `wasm/` directory.
* **`mju_writeNumBytes` with a 32-bit `size_t`** (`src/engine/engine_util_misc.c`). It computes
  `(size_t)1 << (10*(6-i))` for shifts up to 60. With a 32-bit `size_t` that is undefined behaviour, and clang
  compiles it to a trap. The function formats the "Insufficient arena memory" message, so *every* such error killed the
  whole Pyodide interpreter ("Pyodide has suffered a fatal error: unreachable") instead of raising
  `mujoco.FatalError`. Found by running MuJoCo's own tests; located by relinking libmujoco with `--profiling-funcs`.
  The fix does the arithmetic in `uint64_t`. This is a genuine upstream portability bug (any 32-bit target) and worth
  reporting to google-deepmind/mujoco. A grep for similar `size_t` shifts found nothing else, but a wasm32 run under
  `-fsanitize=undefined` would be the thorough check.

### 0002-mujoco-core-bindings-pyodide.patch (mujoco-core sdist)

* **No `_simulate`, no `simulate/` subdirectory** for Emscripten (`mujoco/CMakeLists.txt`) and none in `setup.py`'s
  extension list when `MUJOCO_PYODIDE` is set. It is the GLFW desktop viewer.
* **No `_render`** for Emscripten. It needs the OpenGL `mjr_*` functions, which MuJoCo does not build for Emscripten.
  Left in, it fails to load, and `pyodide.loadPackage` (which preloads every `.so` in a wheel) then failed the whole
  install.
* **`-rpath $ORIGIN` on each extension module** for Emscripten. The extension modules record
  `libmujoco.so.4.1.0` as needed; without a runtime path Pyodide's loader looks for it nowhere and fails with
  `Unexpected call to locateFile("libmujoco.so.4.1.0")`. CMake's Emscripten platform ignores `INSTALL_RPATH`, so the
  flag goes to wasm-ld directly. With it, both `pyodide.loadPackage(wheel)` and a plain unzip into site-packages work.
* **No `-Werror`**. A new compiler (Emscripten's clang 23) on a codebase tested with other compilers is a build break
  waiting to happen; warnings are still shown.
* **Two wasm32 narrowing casts.** `structs_wrappers.cc` passes `mjtSize` (64-bit) counts to `py::bytes`, and
  `batch.cc` puts `m->nv` (64-bit) into a `py::ssize_t` (32-bit on wasm32) initializer list. Both are compile errors
  on a 32-bit target; both get an explicit `static_cast<py::ssize_t>`. (Again worth upstreaming.)

### Not patches, but required build settings (in `build_mujoco.sh`)

* `setup.py` passes CMake the **build machine's** Python headers (`-DPython3_INCLUDE_DIR=<x86_64 python>`), which the
  pybind11 targets use as `-isystem`. pyodide-build rewrites `-I` Python paths but not these, and x86_64 `pyconfig.h`
  on wasm32 fails (`LONG_BIT definition appears wrong`). Fixed by overriding `Python3_INCLUDE_DIR` with the target's
  (taken from `pyodide config get cflags`) in `MUJOCO_CMAKE_ARGS`, which `setup.py` appends last.
* pybind11 asks the build Python for the **extension suffix** and gets `.cpython-314-x86_64-linux-gnu.so`; `setup.py`
  then looks for `...wasm32-emscripten.so`, and on a rebuild silently copies a stale one. Fixed with
  `SETUPTOOLS_EXT_SUFFIX`, `-DPYBIND11_USE_CROSSCOMPILING=ON` and `-DPYTHON_MODULE_EXTENSION`. pybind11 also wipes its
  cached suffix whenever the Python path changes, and pyodide-build uses a new temporary build environment every
  run, so an incremental rebuild must delete `CMakeCache.txt` first (the script always builds from a fresh sdist).
* `-O2` instead of Pyodide's default `-Oz` for libmujoco: it is the physics inner loop. The bindings get `-O3` from
  their own CMake.
* MuJoCo's thread pool needed **no patch**: without `-pthread`, `std::thread` compiles and `pthread_create` fails at
  run time with a clean Python exception (`thread constructor failed: Not supported`).
* `dlopen` of plugin libraries needed no patch: the wheel's `plugin/` folder is empty, so nothing is loaded.

## Results

### Correctness

`mujoco_bench.py` runs natively and in Pyodide and prints every result with `float.hex()`:

* The task's falling ball (`from_xml_string`, 500 `mj_step`s): `qpos = [0, 0, 0.09963281815744901, 1, 0, 0, 0]`,
  in both. The ball rests at z = 0.0996 (radius 0.1 minus contact penetration).
* MjSpec, built in code (plane, a free box, a hinged capsule pendulum, `spec.compile()`, 1000 steps, `spec.to_xml()`):
  identical `qpos`, identical 441-character XML.
* 20 free spheres and boxes, 2000 steps with 50 contacts: identical sum of `qpos` to the last bit.
* A bad XML raises `ValueError`; an arena overflow raises `mujoco.FatalError` (after patch 0001).

Bit-identical results across x86_64 (AVX build) and wasm32 are not guaranteed in general: they hold here because
MuJoCo is compiled with `-ffp-contract=off` and wasm has no fused multiply-add or x87 surprises. Long or chaotic runs
could still diverge if a library function (`sin`, `pow`) differs between glibc and Emscripten's musl. For FunGround
this is good news: a lesson or RL environment recorded on the desktop replays identically in the browser, at least in
the scenes measured.

### MuJoCo's own tests, in Pyodide

The wheel carries MuJoCo's test files; `wasm/mujoco_upstream_tests.mjs` runs them with pytest in Pyodide. Natively all
of them pass.

| File | Pyodide | The failures |
|---|---|---|
| `bindings_test` | 159 / 162 | 3: need the `mujoco.pid` / first-party plugins, not built |
| `specs_test` | 92 / 94 | 2: same plugins |
| `rollout_test` | 63 / 72 | 9: threads (`nthread > 1`, thread pools) |
| `batch_test` | 28 / 54 | 26: `Batch(..., nthread=0)` means "all CPUs" and starts threads; `nthread=1` works |
| `vfs_test`, `minimize_test`, `msh2obj_test` | 20/20, 23/23, 7/7 | |

Single-threaded `mujoco.rollout.rollout(...)` and `batch.Batch(m, n, nthread=1)` work.

### Size

| | raw | gzip -9 | brotli 11 |
|---|---|---|---|
| `libmujoco.so.4.1.0` | 4.36 MB | 1.33 MB | 1.02 MB |
| 9 extension modules (largest: `_structs` 1.38 MB, `_enums` 1.07 MB, `_specs` 1.03 MB) | 4.58 MB | 0.87 MB | 0.63 MB |
| All WebAssembly | 8.94 MB | 2.20 MB | about 1.65 MB |
| The wheel as built | 3.67 MB (a zip: gzip on top gains nothing) | | |
| A wheel of only `.py` and `.so` files | 2.36 MB | | |

The wheel carries 2.7 MB of `doc/`, 0.5 MB of C headers, testdata and `sysid` report templates; none is needed at run
time. For comparison, box2d-python's wheel is about 420 KB and the official `@mujoco/mujoco` JS/WASM engine about 1.1
MB brotli (optimised build). The Python bindings cost roughly 0.6 MB brotli on top of the engine itself.

### Time and memory (Node 22, this container, warm disk cache)

| | Pyodide | Native (Python 3.13) |
|---|---|---|
| Pyodide boot / numpy load | 2.0 to 2.5 s / 0.45 s | n/a |
| Install the wheel: `loadPackage` / unzip | 0.31 to 0.45 s / 0.14 to 0.17 s | n/a |
| `import mujoco` | 0.83 s after `loadPackage`, 1.1 to 1.25 s after unzip | 0.11 to 0.22 s |
| `mj_step`, one resting ball, Python loop | 0.009 ms (loadPackage) to 0.015 ms (unzip) | 0.0026 ms |
| `mj_step`, 20 bodies, Python loop | 0.085 to 0.15 ms | 0.031 to 0.052 ms |
| `mj_step(m, d, nstep=2000)`, 20 bodies, per step | 0.13 ms cold, 0.07 to 0.085 ms warm | 0.041 to 0.044 ms |
| Linear memory after the benchmark | 109 MB (Pyodide + numpy alone: 43 MB) | |

Reading the numbers: the engine itself runs at about half native speed once the JIT has tiered up (`nstep` keeps the
loop in C). From a Python loop, per-call overhead (Python to wasm, pybind11 argument conversion) dominates small
scenes. Modules loaded by `loadPackage` run noticeably faster than ones `dlopen`ed lazily after an unzip, presumably
because `loadPackage` compiles them up front; use `loadPackage` (or micropip). At 0.1 ms per step, a 60 fps game loop
at 2 ms timesteps (8 steps per frame) costs under 1 ms of the 16 ms frame. Not measured: a real browser, a cold HTTP
cache, a phone. Node's V8 is Chrome's, so desktop Chrome should be close; Safari and phones need measuring.

## What failed on the way, and why (all fixed)

1. First bindings build compiled against the x86_64 Python headers (`LONG_BIT definition appears wrong`).
2. Modules were named `*.cpython-314-x86_64-linux-gnu.so`; `setup.py` could not find them, then copied stale ones.
3. wasm32 narrowing errors in `structs_wrappers.cc` and `batch.cc`.
4. `Unexpected call to locateFile("libmujoco.so.4.1.0")`: no rpath.
5. `undefined symbol 'mjr_makeContext'`: `_render` without a renderer.
6. `Pyodide has suffered a fatal error ... unreachable` on any arena-overflow error: the `size_t` shift UB.

## Go / no-go

**Go.** The risky questions are answered: MuJoCo's C, its C++ (`MjSpec`, the XML compiler, qhull) and the
pybind11 bindings all cross-compile with small, understandable patches; error handling (setjmp/longjmp from MuJoCo's
error callback into C++ exceptions, across modules) works under wasm exceptions; results match native exactly; speed is
about half native in C. FunGround can keep one Python API, `import mujoco`, on Windows, Linux, macOS and in the
browser, which is the whole point.

Not covered by this spike and still to do, with rough effort:

| Item | Effort |
|---|---|
| Measure in real browsers (Chrome, Firefox, Safari, a phone): cold download, compile time, memory, steps/s | 0.5 to 1 day |
| Slim the wheel (drop `doc/`, `include/`, tests, testdata, `sysid`): 3.67 MB to about 2.4 MB | 2 h |
| Build the first-party plugins (actuator `pid`, sensors, sdf) into libmujoco statically, if lessons need them | 0.5 day |
| Default `nthread` to 1 on Emscripten in `batch.py` / `rollout.py`, so the defaults work | 1 to 2 h |
| Pin the sdist hash and the MuJoCo commit; add the build + smoke + upstream tests to CI next to box2d | 0.5 day |
| A wasm32 `-fsanitize=undefined` run of the test suite, to look for more 32-bit UB like patch 0001 | 0.5 day |
| Report the two 32-bit issues upstream | 1 h |

About **2 to 3 days** in total to a shipped, CI-built wheel. Two limits are structural and will remain: no threads
(Pyodide has no pthreads build), so parallel rollouts for RL run one environment at a time in the browser (the
desktop keeps them); and no OpenGL renderer (FunGround renders from `MjData` itself, which the unified 3D IR wants
anyway).

## Files

* `wasm/build_mujoco.sh`: the build, end to end.
* `wasm/patches/mujoco/0001-mujoco-c-pyodide-mode.patch`, `0002-mujoco-core-bindings-pyodide.patch`.
* `wasm/mujoco_smoke.mjs` + `wasm/mujoco_bench.py`: load the wheel in Pyodide under Node, check and time it (the bench
  also runs natively: `python wasm/mujoco_bench.py`).
* `wasm/mujoco_upstream_tests.mjs`: run MuJoCo's shipped test files in Pyodide.
