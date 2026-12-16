# DD-002: 3D in the browser: the wire format, the three.js viewer and the worker

| | |
|---|---|
| Stories | FP-30, FP-31, FP-32, FP-33, FP-34 |
| Status | Accepted |
| ADRs | [ADR-0022](../adr/0022-a-wire-format-for-the-3d-ir.md) (wire format), [ADR-0023](../adr/0023-physics-in-a-worker-three-js-on-the-page.md) (worker and page), [ADR-0024](../adr/0024-the-3d-core-runs-without-funground.md) (3D core without FunGround) |

## Problem

The 3D world runs on the desktop and draws itself with FunGround polygons from a numpy renderer: fine for
learning, but about 30–40 ms a frame and flat-shaded. The browser has WebGL and three.js. The MuJoCo wheel now
runs in Pyodide (FP-10, FP-24). The missing piece is a path from the Python world to a GPU renderer that
keeps the renderer-independent 3D IR (ADR-0008) as the only contract.

## Goals and non-goals

- **Goals:**
  - a versioned wire format for the IR
  - a three.js viewer that draws only from that format
  - the 3D world running in Pyodide in a Web Worker
  - an end-to-end demo checked automatically in headless Chromium
- **Non-goals (this sprint):**
  - FunGround's real runner (FP-50)
  - input from the page back into the world (mouse dragging in the browser)
  - texture and material models beyond colour

## Options

**Format.**

| Option | For | Against |
|---|---|---|
| JSON with numbers in lists | readable, no tooling | 20 bodies × 23 numbers ≈ 7 KB a frame; slow to parse at 60 fps |
| **JSON envelope, numbers as base64 float32 arrays** | small (≈ 2.5 KB a frame for 20 bodies); `JSON.parse` + `Float32Array` view, no copying; still one string | not readable by eye (a debug decoder is provided) |
| glTF per frame | a standard | made for static assets, not streams of poses; heavy |
| Binary messages (ArrayBuffer transfer) | smallest, zero-copy | a second code path; Pyodide → JS transfer of bytes needs care; save for later |

**Where things run.**

| Option | For | Against |
|---|---|---|
| Pyodide on the page | simplest | Python's step blocks the page: input and rendering stutter |
| **Pyodide in a Web Worker, three.js on the page** | the page stays responsive; it is how funground-web already runs Python | a message per frame (cheap at this size) |
| three.js in the worker (OffscreenCanvas) | one thread | OffscreenCanvas + WebGL support varies on phones; Python and rendering compete |

## Design

```
 page (main thread)                                     worker
 ──────────────────                                     ──────
 requestAnimationFrame ─── {"tick", dt} ─────────────▶  world.update(dt)      (pull: one tick in flight,
                                                        to_wire(frame, scene,   so frames never queue up)
 viewer.apply(messages) ◀── [mesh…, frame] ───────────  sent_keys)
   mesh: build BufferGeometry once, cache by key
   frame: place instances, camera, light, shadows
 renderer.render()
```

### Messages (version 1)

Every message is a JSON object with `"v": 1` and a `"type"`. Positions are in metres in the world's own frame
(**z up**). The viewer turns z-up into three.js's y-up in one place: a root group rotated −90° about x.

```
 {"v":1, "type":"mesh",  "key":"3f2a…", "vertices": b64(float32 × 3n), "triangles": b64(uint32 × 3m)}
 {"v":1, "type":"frame", "n": 42, "time": 0.7,
  "camera": [ex,ey,ez, tx,ty,tz, ux,uy,uz, fov],
  "light":  [dx,dy,dz, ambient],
  "background": [r,g,b,a] | null,
  "meshes": ["3f2a…", "9be1…"],                 the keys this frame uses; instances name them by index
  "instances": b64(float32 × 23 each):   mesh index, position(3), rotation(9, row-major), scale(3),
                                         colour(4), id, layer, outline
  "segments":  b64(float32 × 11 each):   start(3), end(3), colour(4), width
  "shadows":   b64(float32 × 5 each):    position(3), radius, darkness}
```

- **Meshes** are sent once. The sender keeps the set of keys it has sent (`sent`), and sends a mesh message
  before the first frame that uses it. Keys are content hashes (ADR-0008), so two identical solids share one.
- **Little-endian float32** is what every browser and Pyodide use. float32 is enough for drawing: under a
  micrometre at room scale. The physics stays float64.
- **Version.** A viewer refuses messages with a higher `v`. New fields are added with defaults; changing a
  field's meaning raises `v`.

### Python side: `funground_physics.three._wire`

- `to_wire(frame, scene, sent) -> list[dict]`: the mesh messages needed, then the frame message.
- `from_wire(messages, meshes) -> Frame`: the decoder, for tests and debugging; it fills `meshes`.
- `World.wire(sent)` returns `to_wire(*self.frame(), sent)`.

### Browser side: `web/`

| File | Role |
|---|---|
| `viewer.js` | `Viewer(canvas)`: `apply(message)` and `render()`. three.js `MeshStandardMaterial`, one directional light with shadow maps, hemisphere light from `ambient`, instances as `Mesh` objects reused by slot |
| `worker.js` | loads Pyodide, numpy, the MuJoCo wheel and the package; runs a sketch's `setup()` and answers each `tick` with wire messages |
| `demo.html` | a canvas, the viewer, the worker, a status line (load time, fps, step ms) |
| `demo_world.py` | the demo's world: falling shapes on a floor |
| `tools/serve_web.py` | serves `web/`, three.js, Pyodide, the wheels and a zip of the package |

### Without FunGround (ADR-0024)

`three` imports FunGround only where it draws or reads input, and parses colours itself when FunGround is not
installed (the CSS colour names, hex and tuples, the same as FunGround accepts). So the world and its wire
messages work in a worker that has no FunGround.

## Testing

| Criterion | Check |
|---|---|
| meshes sent once | `test_wire_sends_each_mesh_once` |
| round trip | `test_wire_round_trips_a_frame` (equal after float32 rounding) |
| < 4 KB a frame for 20 bodies | `test_wire_frame_is_small`, measured size recorded |
| viewer draws the stream | Playwright: `tools/check_viewer.mjs` loads `web/viewer_check.html` with a stream recorded by `tools/record_stream.py`; checks pixel colours under three known bodies and that a newer version is refused; saves a screenshot |
| 3D in Pyodide | `wasm/three_smoke.mjs`: same `state_hash` as native |
| end to end | Playwright: `tools/check_demo.mjs` opens `demo.html`; two screenshots differ where bodies fall; fps recorded |

## Risks and open questions

- **First load** (Pyodide + numpy + MuJoCo ≈ 2.5 MB of WebAssembly plus Python): measure it; caching and a
  loading screen come later.
- **Shadows:** a directional light's shadow camera must cover the ground; it is sized from the ground's
  instance bounds.
- **To agree with the Manifold session (FP-52):** this format is the proposal for the shared 3D IR.

## Changes while building

| Story | Change | Why |
|---|---|---|
| FP-32 | The browser checks are Node scripts (`tools/*.mjs`), not Python | Playwright for Node is what the machines and CI images have with a browser; Playwright for Python would need its own browser download. The page logic is JavaScript either way. |
| FP-32 | The viewer ignores `shadows` ops | They are the blob shadows of the flat renderer; three.js casts real shadows from the light. They stay in the format for renderers without shadow maps. |
| FP-32 | Segment `width` is ignored | WebGL draws lines one pixel wide. Thick lines (three.js `Line2`) can come when something needs them. |
| FP-32 | Normals are "creased" at 30° | Spheres and capsules shade smoothly and boxes keep sharp edges, from the same triangle list, with no per-mesh flag in the format. |
| FP-33 | The package's top-level 2D names load on first use | `import funground_physics.three` loaded the parent package, which imported Box2D; the 3D page would download Box2D and cffi for nothing |
| FP-33 | `state_hash` is compared as hex text | JavaScript rounds integers above 2⁵³ |
| FP-34 | The worker also sends `status`, `ready` and `error` messages, and receives a `start` message with the URLs | so the page can show loading progress, and the same worker can run any sketch (`demo.html?sketch=…`) |
| FP-34 | The page gets one JSON string per tick, not objects | one `json.dumps` in Python and one `JSON.parse` in JavaScript cost less than converting nested objects through Pyodide's bridge |
| FP-34 | The server makes `/funground_physics.zip` on each request | the worker unpacks one file, and an edit to the package is picked up on reload |

## In short

Python sends meshes once and then small frames (base64 float32 arrays in JSON) from a Web Worker. three.js on
the page caches the meshes by key, places the instances, turns z-up into y-up in one place and draws with
real lights and shadows. The format is versioned and is the candidate shared 3D IR.
