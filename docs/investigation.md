# Technical investigation (Deliverable A, with the first 2D prototype)

Read-only investigation of funground, funground-web and funground-cairo-wasm, done on 2026-12-15 against
funground `main` at `0d00b52`. Jargon is explained where it is first used.

## 1. Where physics plugs into funground

```
 learner's sketch (same file on a computer and in the browser; no async)
      │  world.update(); world.draw()
      ▼
 funground_physics ──────────────► Box2D (_box2d.py, the only importer)
      │  f.circle / f.rect / f.push / f.rotate ...
      ▼
 funground draw-op IR (ir.py: frozen dataclasses, one Frame a loop)
      │
      ├──► Cairo renderer (computer: pygame window, PNG, PDF, SVG)
      └──► Canvas 2D renderer (browser: funground-web, Pyodide in a Web Worker)
```

- **Rendering needs nothing new in 2D.** The world draws with ordinary funground calls, so its picture is IR like any
  other drawing, and both renderers already draw it. A body's `look` replaces its plain shape, so what is drawn and
  what collides are independent.
- **The provider boundary** (funground's rule that a backend library is imported by one module only) is kept:
  `box2d` is imported by `_box2d.py` alone, and a test checks it.
- **Packaging follows funground-ml.** A separate distribution (`funground-physics`), so the core keeps its
  dependencies and its Python 3.11 floor. Later, a small stub in the core, as `funground/ml/__init__.py` is,
  would allow `from funground import physics` (a core change: the maintainer's decision).
- **Naming trap checked.** No module in the package has the name of a public funground function.
- **The loop.** funground has `draw()` once a frame and the live value `f.delta_time`. Physics needs a fixed time
  step, so `World.update()` keeps an *accumulator* (time owed to the simulation): it takes as many 1/60 s steps as
  the frame's time pays for, and carries the rest. At most 8 steps an update, so a long pause is not replayed.
- **Controls exist already.** `f.create_slider`, `f.create_button` and `f.create_checkbox` drive the example; no
  new UI was needed.

## 2. Box2D: versions and platforms

| | funground | box2d-python 0.1.2 (stable) | box2d-python 3.2.0rc1 |
|---|---|---|---|
| Python | 3.11 – 3.14 | 3.12, 3.13 only | 3.12 and later (one *abi3* wheel: built once, runs on every later Python) |
| Windows x64 | ✔ | ✔ | ✔ |
| macOS arm64 / x64 | ✔ / ✔ | ✔ / ✘ | ✔ / ✔ |
| Linux x64 / arm64 | ✔ / ✔ | ✔ / ✘ | ✔ / ✔ |
| Pyodide wheel | Pyodide 314 (Python 3.14) | ✘ | built for Pyodide 0.29 (Python 3.13): **does not load in Play** |
| Licence | LGPL-2.1-only | MIT | MIT (Box2D: MIT) |

**Recommendation:** pin `box2d-python==3.2.0rc1` deliberately (it is in `pyproject.toml` with a comment), and move to
3.2.0 when it is released. The binding is actively maintained (last commit 2026-12-14), documented, and uses *cffi*
(a standard way for Python to call C), which Pyodide ships. funground-physics therefore needs Python 3.12 or later;
funground itself keeps 3.11.

## 3. What the prototype showed

`examples/bouncing_balls.py`: walls, a tilted shelf, 14 balls; sliders for bounce, friction, gravity and speed;
buttons for reset and shake; click to drop a ball; space pauses, the right arrow steps one frame; a ball flashes when
it lands (collision events).

- **Worked as is:** bodies, materials, contact events, writing position and velocity (which `reset()` needs), and
  `world.state_hash`, a number that summarises the whole simulation, so a test can prove that two runs agree.
- **Needed care:** units and direction. Box2D is tuned for objects of 0.1 to 10 metres; a sketch is in pixels. The
  world takes `scale` (pixels per metre, default 50) and flips y, and angles are degrees, clockwise on screen, as
  `f.rotate` takes them. A learner never meets a metre unless they want to.
- **Changing a running world:** the example sets gravity and each shape's bounce and friction through `world.native`
  and `body.native` (the escape hatch). If learners want this often, `world.gravity` and `body.bounce` should
  become properties.
- **Found in funground, not physics:** without a window, `f.delta_time` is the real time a frame took (microseconds),
  so a sketch that moves by `delta_time` records in slow motion with `save_gif`. `tools/record_example.py` works
  around it. funground could use `1 / fps` for `delta_time` while recording: a question for the maintainer.
- **Speed:** 14 balls and 5 fixed bodies step far faster than the frame; the time goes to drawing.

## 4. Box2D in the browser: built and checked

box2d-python 3.2.0rc1 builds for Pyodide 314.0.7 with **funground-cairo-wasm's toolchain unchanged** (Emscripten
5.0.3, pyodide-build 0.39.1): no patches, 14 seconds. `wasm/build_box2d.sh` does it from the checked PyPI source;
`wasm/smoke.mjs` loads the wheel in Pyodide under Node and runs `funground_physics` on it.

| Measured | Result |
|---|---|
| Wheel | `box2d_python-3.2.0rc1-cp314-cp314-pyemscripten_2026_0_wasm32.whl`, **424 KB** (the engine `.so` is 508 KB unpacked) |
| Extra Pyodide package | `cffi` (in the Pyodide distribution; the runner's `loadPackage` fetches it) |
| Threads | none (`HAS_THREADS` False), as Pyodide is single-threaded: no cross-origin isolation needed |
| 20 balls in a box, 10 s | settles, 96 collisions; **0.034 ms a step** in WebAssembly, 0.008 ms natively |
| Same scene, native Linux x64 and WebAssembly | **identical `state_hash`** (16019189512025169265): the simulation is bit-for-bit the same |
| Pyodide boot / loading cffi and the wheel | about 2 s / 0.2 to 0.3 s, under Node (a browser on a cold cache will be slower) |

The identical hash matters: a sketch shared from a computer behaves the same in Play, and tests can check the
browser against the desktop. Box2D v3 is designed for cross-platform determinism; this confirms it for this pair. It
should still be checked on Windows and macOS arm64 before it is promised.

**Not yet checked:** the wheel inside funground-web's runner with funground itself (the smoke test replaces funground
with a stand-in that records drawing calls), a real browser, and a phone. The runner already supports packages loaded
on demand when a sketch imports them, so `funground_physics` and the wheel would load only for physics sketches.

## 5. 3D: one scene description for physics and Manifold

### 5.1 What funground's 2D design suggests

In 2D, the sketch never talks to Cairo: it emits IR (draw ops), and a renderer replays it. The same idea in 3D gives
one description that Manifold solids, physics bodies and hand-placed shapes all produce, and every renderer reads:

```
 Manifold solids ─┐        ┌─ physics (2D: Box2D → 2D IR, unchanged)
 3D primitives  ──┼─► 3D scene IR ◄─┤  3D engine adapter: build once, then a pose per body per step
 build123d (desktop, tessellated) ┘ └─ (MuJoCo, or the engine the bake-off chooses)
                         │
        ┌────────────────┼──────────────────────┬─────────────────────┐
        ▼                ▼                      ▼                     ▼
 software renderer   browser: three.js     desktop GPU window      export: glTF/GLB,
 (numpy → Cairo      (WebGL2, in the       (pygfx/wgpu or          3MF/STL (Manifold)
  surface: tests,     Pyodide worker on     moderngl)
  goldens, thumbs)    an OffscreenCanvas)
```

**The IR differs from 2D in one way: meshes are retained.** Re-sending every triangle every frame is too slow, so:

- *resources*, sent once and named by a content hash: `Mesh` (positions, triangles, optional normals and colours),
  `Material` (glTF's: base colour, metallic, roughness, emission, alpha);
- *primitives* that need no mesh: box, sphere, capsule, cylinder, plane (also MuJoCo's own geom types);
- *per-frame ops*, frozen dataclasses as in 2D: `Instance(id, resource, position, rotation, scale, material)`,
  `Camera`, `Light`, `Line` and `Points` (for contacts, joints, forces), `Label`.

A physics frame is then just the new pose of each instance: a single float array, cheap to send to a worker.
glTF supplies the vocabulary (and a free export), MuJoCo's flat geom list is almost exactly the per-frame part, and
Manifold's mesh output maps straight onto `Mesh`.

**Why a software renderer as well.** funground's tests compare pictures with goldens. A GPU renderer does not give
the same pixels on every machine; a small numpy rasteriser (flat or Lambert shading, a depth buffer) does, works
on the desktop and in Pyodide alike, and draws into the Cairo surface funground already has. It is the reference;
the GPU renderers are for speed and interaction.

### 5.2 3D physics engines (research summary; sizes measured from the npm packages)

| Engine | Python | WebAssembly (Brotli) | Collides concave meshes (a Manifold cup) | Joints and motors | Fits |
|---|---|---|---|---|---|
| **MuJoCo** 4.1 | official, mature | official JS, 1.25 MB; no Pyodide wheel | no: convex hulls (decompose, or SDF plugins) | best | robots, creatures, RL |
| **Rapier** | official, but *alpha* | official JS, 0.85 MB; Pyodide build plausible, unchecked | yes (triangle meshes) | yes, plus an MJCF loader | creative play, maybe robots |
| **Jolt** | third-party only | JS, 0.51 MB | static meshes; dynamic ones are limited | yes | creative play |
| Bullet, PhysX, Genesis, Brax, ODE | | stale, GPU-only or none | | | not for funground |

(Manifold itself is 0.17 MB Brotli in WebAssembly; the OpenCascade kernel behind build123d is about 5.7 MB, which is
why build123d-style modelling stays on the desktop and only its triangles enter the IR.)

**Running a 3D engine in the browser.** Two ways, as with Box2D:

1. *A Python wheel built for Pyodide* (what was just done for Box2D). Learner code is identical everywhere, and
   desktop and browser run the same engine build. MuJoCo's Python package is C++ with pybind11-style bindings, and
   Pyodide builds many of those; this is a spike, not a given.
2. *The engine's own JS build, loaded into the same Web Worker as Pyodide*, and called from Python through
   Pyodide's JavaScript bridge. Because both are in one worker, the calls are synchronous: no `async` in learner
   code and no cross-origin isolation. (A JS engine on *another* thread would need SharedArrayBuffer and
   cross-origin isolation; avoid that.) The cost: a second binding to keep the same as the desktop's.

### 5.3 Recommendation

- **Adopt the retained 3D IR**, owned by funground and shared with the Manifold work. This is the decision to make
  *with* that session, before either builds a viewer.
- **Do not choose the 3D engine yet.** Run the bake-off in 5.4; the deciding question is whether learners will
  mostly drop printed (often concave) objects or build jointed creatures. If both, MuJoCo for creatures and RL plus
  convex decomposition may be enough; Rapier is the alternative if one engine must do concave play well.
- **Do not use MuJoCo Studio as funground's 3D view.** It would be a second window on the desktop and a large
  download on a phone; it stays useful as an *inspection* tool for advanced robotics models.

### 5.4 Spikes, in order

1. **3D IR and two renderers** (with the Manifold session): a Manifold solid and three primitives as IR; drawn by the
   numpy rasteriser into a funground canvas, and by three.js on an OffscreenCanvas in the Pyodide worker. Measure
   download, first frame and frame rate on a mid-range phone.
2. **MuJoCo for Pyodide**: try `pyodide build` on `mujoco-core` 4.1. If it fails within a day, try the JS build in
   the Pyodide worker through the bridge.
3. **3D physics bake-off on one scene**: 20 Manifold objects including a concave cup, and a hinged arm with a motor;
   MuJoCo against Rapier (Python and JS). Record size, start-up, step time on a phone, and how the cup behaves.
