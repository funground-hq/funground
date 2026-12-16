# Sprint 3: see the 3D world in the browser

| | |
|---|---|
| Dates | 2026-12-16 |
| Goal | A 3D physics world runs in the browser's Python, and three.js draws it from the renderer-independent 3D IR |
| Capacity | 18 points |
| Status | in progress |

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
- [ ] `web/demo.html` starts Pyodide in a Web Worker, runs a falling-shapes world, and streams frames to the viewer
- [ ] checked in headless Chromium: bodies move between two screenshots; the frame rate is measured and recorded
- [ ] `tools/serve_web.py` serves it locally with the right headers and paths

**Design:** DD-002 · **ADRs:** ADR-0023 · **Status:** planned

## Risks

- Pyodide and the MuJoCo wheel are large: the first load may take seconds. Measure it; do not optimise yet.
- Shadows in three.js need a light frustum sized to the scene. Derive it from the ground size.
