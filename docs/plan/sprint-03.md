# Sprint 3: see the 3D world in the browser

| | |
|---|---|
| Dates | 2026-12-16 |
| Goal | A 3D physics world runs in the browser's Python, and three.js draws it from the renderer-independent 3D IR |
| Capacity | 18 points |
| Status | closed |

```
   Web Worker (Pyodide)                                  page (main thread)
 ┌──────────────────────────────┐   wire messages     ┌──────────────────────────┐
 │ three.World ── MuJoCo wheel  │ ──────────────────▶ │ three.js viewer          │
 │      │ frame()               │  "mesh" once each   │  meshes cached by key    │
 │      ▼                       │  "frame" per tick   │  instances, camera,      │
 │ Scene + Frame (the 3D IR) ───┼─▶ to_wire()         │  lights, shadows → WebGL │
 └──────────────────────────────┘                     └──────────────────────────┘
```

## Stories

### FP-30: Design the wire format for the 3D IR (points: 2)

**As** a renderer author, **I want** a documented, versioned message format for scenes and frames,
**so that** three.js, a GPU renderer or a file can all consume the same stream.

**Acceptance criteria**
- [x] DD-002 describes the messages, versioning, the coordinate convention and how meshes are cached
- [x] ADR-0022 records the format choice (JSON with base64 typed arrays) and the alternatives

**Design:** [DD-002](../design/DD-002-3d-in-the-browser.md) · **ADRs:** ADR-0022, and ADR-0023 (worker and page), ADR-0024 (3D core without FunGround), which the design needed · **Status:** done

**Done notes:** DD-002 compares the options for the format and for where things run, then specifies messages
v1, the pull protocol, the files and a test for each criterion.

### FP-31: Serialise the IR (points: 3)

**As** the browser runner, **I want** `to_wire(frame, scene, sent)` to give JSON-ready messages, **so that**
frames can cross from the worker to the page.

**Acceptance criteria**
- [x] each mesh is sent once (by its content key); later frames refer to it by key
- [x] `from_wire` round-trips to equal `Frame` and `Mesh` objects (test)
- [x] a frame of a 20-body scene is under 4 KB of JSON (measured)

**Design:** DD-002 · **ADRs:** ADR-0022 · **Status:** done

**Done notes:** `three/_wire.py` (`to_wire`, `from_wire`, `WireSender`), tests in `tests/test_wire.py`.
Measured: a 20-body frame is **3645 bytes**; the first frame with 4 meshes is 22875 bytes. Making the worker
run without FunGround showed that the whole package, not only `three`, imported FunGround at load time:
ADR-0024 now covers the package. Colour names fall back to a copy of FunGround's own (X11) table, kept in step
by `tools/sync_colornames.py`.

### FP-32: A three.js viewer for the wire format (points: 5)

**As** a learner in the browser, **I want** the 3D world drawn with WebGL, **so that** it is fast and smooth,
with real lighting and shadows.

**Acceptance criteria**
- [x] `web/viewer.js` draws a recorded stream: meshes, instances, colours, camera, light, ground, shadows
- [x] checked in headless Chromium: a screenshot shows the scene, and the pixels under known bodies have their colours
- [x] it converts z-up (ours) to y-up (three.js) in one place

**Design:** DD-002 · **ADRs:** ADR-0023 · **Status:** done

**Done notes:** `web/viewer.js` (three.js 0.187, from npm via `web/package.json`), `web/viewer_check.html`,
`tools/record_stream.py`, `tools/check_viewer.mjs` (headless Chromium with software WebGL). The pixels under the
red box, blue ball and green capsule are within 0.04–0.07 of their colours' chroma (the limit is 0.12). z-up
becomes y-up in one matrix, `Z_UP`, used by the root group and `zUp()`. The shadow camera is sized from the
ground's bounds. Changes from the design are listed in DD-002, "Changes while building".

![The viewer check](../images/viewer_check.png)

### FP-33: The 3D world in Pyodide (points: 3)

**As** a learner in the browser, **I want** `funground_physics.three` to run in Pyodide, **so that** the
desktop's 3D sketches run unchanged.

**Acceptance criteria**
- [x] `wasm/three_smoke.mjs` loads the MuJoCo wheel and numpy, builds a scene, and steps it 300 times
- [x] its `state_hash` equals native's for the same scene
- [x] it reports the time per step and per frame serialisation

**Design:** DD-002 · **ADRs:** — · **Status:** done

**Done notes:** `wasm/three_scene.py` (one scene, run both ways) and `wasm/three_smoke.mjs`. The `state_hash` is
the same, `c79e9b5e4827f6b0`, from native x86_64 Python 3.13 and from wasm32 Python 3.14 in Pyodide. In Pyodide a
step of 20 bodies takes 1.57 ms (native 0.39–0.53 ms), and a frame's wire messages 0.16–0.23 ms. Found while
building: importing `funground_physics.three` loaded the top-level package, which imported Box2D. Its 2D names now
load on first use (`test_3d_loads_without_box2d`), so the 3D page loads neither Box2D nor cffi. Details are in
[wasm.md](../developer/wasm.md).

### FP-34: An end-to-end browser demo (points: 5)

**As** a learner, **I want** to open a page and see 3D physics, run by Python, drawn by three.js, **so that**
the whole path is proven.

**Acceptance criteria**
- [x] `web/demo.html` starts Pyodide in a Web Worker, runs a falling-shapes world, and streams frames to the viewer
- [x] checked in headless Chromium: bodies move between two screenshots; the frame rate is measured and recorded
- [x] `tools/serve_web.py` serves it locally with the right headers and paths

**Design:** DD-002 · **ADRs:** ADR-0023 · **Status:** done

**Done notes:** `web/demo.html`, `web/worker.js`, `web/demo_world.py`, `tools/serve_web.py`, `tools/check_demo.mjs`;
how to run it is in [web/README.md](../../web/README.md). Measured in headless Chromium with software WebGL
(SwiftShader), 800 × 500:

| | |
|---|---|
| ready (Pyodide 1.8–2.0 s, numpy + MuJoCo 0.54–0.58 s, package + sketch 1.1–1.2 s) | 3.4–3.8 s |
| first frame on screen, from opening the page | 4.0–4.5 s |
| frames per second (25–40 shapes) | 42–43 |
| a tick's physics, average / worst in a second | 6.4 ms / 23 ms |
| a tick's wire messages | 1.2–1.8 ms |
| pixels changed in 5–8 s | 40–42 % |

The worst ticks are the ones that add a shape: adding or removing a body rebuilds the MuJoCo model
(ADR-0010). That is backlog story FP-61.

![The browser demo](../images/browser_demo.png)


## Risks

- Pyodide and the MuJoCo wheel are large: the first load may take seconds. Measure it; do not optimise yet.
- Shadows in three.js need a light frustum sized to the scene. Derive it from the ground size.

## Review

- 5 of 5 stories done, 18 points. Tests: 141 → 142, all passing. New browser checks: `tools/check_viewer.mjs`,
  `wasm/three_smoke.mjs`, `tools/check_demo.mjs`.
- The whole path works. Python in a Web Worker steps MuJoCo, turns each frame into about 3.7 KB of wire
  messages, and three.js on the page draws it at 42 fps, with real lights and shadows, on a software
  renderer.
- Pyodide's results are bit-identical to native Python's (the same `state_hash`).
- Found while building:
  - The whole package imported FunGround (ADR-0024 widened) and Box2D at load. The 2D names now load on
    first use, so the 3D page downloads neither Box2D nor cffi.
  - A 64-bit hash compared in JavaScript is rounded above 2⁵³, so it is printed as hex.
  - Adding a body costs a full model rebuild: about 20 ms in the browser (FP-61).
- Checked at close with `ci/run_checks.sh --browser` (2D Pyodide smoke, 3D Pyodide smoke, viewer, demo).

## Retrospective

- **Keep:** a recorded stream for the viewer. The viewer was built and checked without Pyodide in the loop,
  so the end-to-end story only had to join working parts.
- **Change:** the design named Python checks for the browser. The tools on hand decide the language: Node's
  Playwright is installed with its browser. Design docs now get a "Changes while building" table, filled in
  as the build goes.
- **Try:** measure the worst frame, not only the average. The average (6 ms) hid the 23 ms rebuilds.
