# 3D in the browser: how it works and where its limits are

The design is [DD-002](../design/DD-002-3d-in-the-browser.md) (with ADR-0022, ADR-0023 and ADR-0024); how to
run it is in [web/README.md](../../web/README.md). This page is the map for changing it.

## The path of one frame

```
 page (main thread)                                   Web Worker (Pyodide)
 ──────────────────                                   ────────────────────
 requestAnimationFrame ──{tick, seconds}────────────▶ sketch.update(world, seconds)   physics: world.update()
                                                       sender.messages(world)          the 3D IR as wire messages
 JSON.parse                ◀──{messages, json, ──────  json.dumps
   viewer.apply(message)       stepMs, steps, wireMs}
     "mesh"  → BufferGeometry, once per key
     "frame" → place instances, camera, lights
 viewer.render()  → WebGL
```

- **Pull, not push.** The page asks for a frame only when the last one has arrived. One tick is in flight at a
  time, so a slow worker never builds up a queue: the world slows down instead (`update()` runs at most 8
  steps, ADR-0003).
- **One string a tick.** Python's `json.dumps` and JavaScript's `JSON.parse` are cheaper than handing nested
  objects across Pyodide's bridge.
- **z up becomes y up in one place:** `Z_UP` in `viewer.js`, a turn of −90° about x, used by the root group
  and by `zUp()` for the camera and the light.

## The files

| File | Role | Checked by |
|---|---|---|
| `funground_physics/three/_wire.py` | the IR as messages (format v1); `WireSender` remembers which meshes a receiver has, and builds frames straight from the world's arrays (`World._draw_arrays`, FP-63), byte-identical to `to_wire(*world.frame())` | `tests/test_wire.py` |
| `web/viewer.js` | three.js: meshes cached by key, instances reused by slot, a sun with shadow maps sized to the ground | `tools/check_viewer.mjs` (pixel colours under known bodies) |
| `web/worker.js` | loads Pyodide, numpy, the MuJoCo wheel and the package zip; runs a sketch | `tools/check_demo.mjs` |
| `web/demo.html` | the page: viewer, worker, status line; query parameters reach the sketch as `options` | `tools/check_demo.mjs` |
| `tools/serve_web.py` | serves the repository, mounts Pyodide and the wheels, zips the package on request | used by both checks |
| `wasm/three_scene.py`, `wasm/three_smoke.mjs` | the same scenes natively and in Pyodide; equal `state_hash` | `ci/run_checks.sh --browser` |
| `tools/phone_budget.mjs`, `web/budget_world.py` | the phone budget | run by hand |

## Writing a sketch for the browser

A browser sketch is a module with `setup()`, which returns a `three.World`, and optionally
`update(world, seconds)`. It differs from a desktop sketch in three ways:

- there is no FunGround in the worker, so it never calls `world.draw()` or `f.*`; the page draws
- `update()` needs its `seconds`, given by the worker
- input from the page (mouse, keys) does not reach the world yet

## Limits, measured

| | | where |
|---|---|---|
| first frame after opening the page | 4.0–4.5 s (Pyodide ≈ 2 s, numpy + MuJoCo ≈ 0.6 s, package + sketch ≈ 1.1 s) | Sprint 3 |
| frame message, 20 bodies | ≈ 3.7 KB; the first, with meshes, ≈ 53 KB | FP-31, FP-33 |
| phone budget (estimated) | up to 30 moving bodies at 60 fps, up to 40 at 30 fps | [wasm.md](wasm.md), FP-41 |
| adding or removing a body | rebuilds the model: up to ≈ 20 ms in the browser | FP-34, backlog FP-61 |
| line widths | ignored: WebGL lines are one pixel wide | DD-002 |
| `Shadow` ops | ignored: three.js casts real shadows | DD-002 |

## In short

Python steps the world in a Web Worker and sends small JSON messages; three.js draws them on the page. The page
pulls one frame at a time. The limits that matter are the first load (about 4 s) and the phone's CPU, about
30 bodies at 60 fps.
