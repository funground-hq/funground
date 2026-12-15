# Architecture

## 1. The layers

A learner's sketch never talks to a physics engine or a renderer directly. Each layer only knows the one below it:

```
 ┌──────────────────────────────────────────────────────────────────────────────┐
 │  learner's sketch (setup() / draw(), same file on a computer and in a browser) │
 └───────────────┬──────────────────────────────────────┬───────────────────────┘
                 │ world.ball(...), world.update(),      │ env.reset(), env.step(a)
                 │ world.draw()                          │ (learn layer, optional)
                 ▼                                       ▼
 ┌───────────────────────────────┐   ┌────────────────────────────────────────┐
 │ 2D World  (_world2d, _body2d, │   │ learn.Environment builds a World (2D,   │
 │ _joints2d)  pixels, degrees,  │◄──┤ or 3D via make_world), turns actions    │
 │ y down                        │   │ into motors/thrusts, reads observations │
 ├───────────────────────────────┤   └────────────────────────────────────────┘
 │ 3D World  (three/_world3d)    │◄──────────────┘
 │ metres, degrees, z up         │
 └───────┬───────────────────────┘
         │ plain function calls, engine units (metres, radians)
         ▼
 ┌───────────────────┐         ┌──────────────────────┐
 │ _box2d.py         │         │ three/_mujoco.py     │   the provider boundary:
 │ (imports box2d)   │         │ (imports mujoco)     │   one importer per engine
 └───────┬───────────┘         └──────────┬───────────┘
         ▼                                ▼
   Box2D v3 (C) via                 MuJoCo 4.1 (C) via
   box2d-python (cffi)              mujoco-core (pybind)
```

**Why this shape:** the learner's units (pixels, degrees, "y grows downwards") are funground's, not the
engine's; the translation happens in exactly one place per dimension. And because only `_box2d.py` and
`_mujoco.py` touch an engine, replacing an engine (say, Rapier for 3D) means rewriting one file. Tests enforce it
(`test_only_the_adapter_imports_box2d`, `test_only_the_adapter_imports_mujoco`).

## 2. Drawing paths

Physics produces *where things are*; drawing is a separate path that always ends in funground's own drawing
calls, so it works wherever funground works (window, PNG, PDF, SVG, browser).

### 2D

```
 World.draw()
   └─ _draw2d.draw_world: for each body
        f.push(); f.translate(x, y); f.rotate(angle)
        body.look(body)  or  plain shapes from body.parts (kept in pixels when added)
        f.pop()
   └─ joints: hinges as small circles, springs as zigzags, ropes dashed
                 │
                 ▼
 funground draw-op IR (frozen dataclasses, one list per frame)
                 │
     ┌───────────┴───────────┐
     ▼                       ▼
 Cairo (desktop:         Canvas 2D / Cairo-WASM
 window, PNG, PDF)       (browser, funground-web)
```

`_draw2d.py` never imports Box2D: it reads `body.x`, `body.y`, `body.angle` and `body.parts`. A body's `look`
callback replaces its plain shape, so what you *see* and what *collides* are independent (a sprite on a box).

### 3D

3D follows the same idea (a renderer-independent IR), with one difference: meshes are big, so they are
**retained**, sent once and referred to by a content hash afterwards.

```
 World3D.frame()  ─────────────►  (Frame, Scene)
                                    │       │
     Scene.meshes {key: Mesh}  ◄────┘       │   retained: key = sha1 of vertices+triangles (16 hex chars)
     Frame.ops [Camera, Light,              │   per frame: small frozen dataclasses
                Instance(mesh key, position, 3x3 rotation, scale, colour, id, layer),
                Shadow, Segment]  ◄──────────┘
                     │
     ┌───────────────┼────────────────────────┬──────────────────────────┐
     ▼               ▼                        ▼                          ▼
 _render.draw_frame  three.js (browser,    pygfx / moderngl         export (glTF,
 numpy projection →  WebGL)  — future      (desktop GPU) — future   3MF) — future
 f.polygon per triangle
 (painter's algorithm)
```

- **Instances, not meshes, change per frame.** One unit sphere mesh serves every ball (scaled by the
  instance); a physics frame is just new positions and rotations.
- **The projection renderer** (`_render.py`) transforms each triangle, culls faces turned away (*back-face
  culling*), shades by one light (*flat Lambert shading*: brightness = ambient + (1 − ambient) · max(0, n·l)),
  sorts far-to-near (*painter's algorithm*: paint the distant things first, near things over them) and draws
  `f.polygon`s. Layers order things that sort badly: 0 floor, 0.5 shadows, 1 objects. Good for a few thousand
  triangles; a GPU renderer is for more.
- **Manifold solids** (from the parallel 3D-printing work) enter as `Mesh.from_manifold(...)` and become the
  same Instances as everything else.

## 3. One frame, step by step

```
 draw() called by funground, about 60 times a second
 │
 ├─ world.update()                       seconds = f.delta_time (or given)
 │    ├─ clear last frame's touches/sensed lists
 │    ├─ waiting += seconds × speed      (capped at MAX_STEPS_PER_UPDATE × step_size = 8/60 s)
 │    ├─ while waiting ≥ step_size:      ┌──────── one fixed step (World.step) ───────────┐
 │    │     step()                       │ 1. body._apply_pending(): thrust/twist owed   │
 │    │     waiting −= step_size         │    become forces (× mass) for this step       │
 │    │                                  │ 2. engine step (2D: 4 substeps; 3D: 8)        │
 │    │                                  │ 3. time += step_size; steps += 1              │
 │    │                                  │ 4. read begun contacts / sensor events        │
 │    │                                  │    → world.touches(), on_touch(a, b)          │
 │    │                                  └────────────────────────────────────────────────┘
 │    └─ body._clear_pending() for all  (thrust lasts one frame; sleeping bodies woken)
 │
 └─ world.draw()                         IR as above
```

The accumulator (`waiting`) is what makes the simulation independent of frame rate: a 30 fps phone and a
144 Hz monitor take the same physics steps per simulated second; the leftover fraction carries to the next frame.

In 3D one more thing happens per step: `mj_forward` recomputes derived positions (see implementation notes,
"MuJoCo's positions lag"), and the contact list is diffed against the previous step's to find contacts that
*began* (MuJoCo gives contacts, not begin/end events).

## 4. The learning layer

```
            Environment (learn/_env.py)                              learners (learn/_learners.py)
 reset(seed) ─► make_world() ─► build(world)                          LinearPolicy: weights · obs
                                  │                                   random_search / hill_climb /
 step(action) ─► clip/validate    │                                   cross_entropy: try weights,
       │         for frame_skip:  ▼                                   keep the best
       │           act(action); world.step(); clear pending           QTable + q_learning: discrete
       │         observe(), reward(), done(), info()                         │
       ▼                                                                     │
 (obs, reward, terminated, truncated, info)  ◄── evaluate / run_episode ─────┘
       │
       ├─► as_gymnasium() → _gym.wrap → gymnasium.Env (numpy arrays) → Stable-Baselines3, CleanRL …
       └─► Player / play() (learn/_play.py) → draws in a sketch; keyboard, random or a policy acts
```

- **Gymnasium-shaped, not Gymnasium-dependent.** The return values match Gymnasium's API exactly, so the wrapper
  is thin, but nothing in the core imports gymnasium or numpy (they are hard to guarantee in the browser).
- **Engine-agnostic.** `make_world()` returns a 2D World by default; `Reach3D` overrides it to return a
  `three.World`. Both worlds have `step()`, `_bodies` and `draw()`, which is all `Environment` needs.
- **Determinism per seed.** The world is rebuilt from scratch on every `reset`, and all randomness comes from
  `self.random`, so the same seed gives the same episode (tested for every environment).

## 5. Module map

| Module | Responsibility | Imports |
|---|---|---|
| `_world2d.py` | `World`: units, accumulator, body/joint makers, layers, events, queries, snapshot/reset, drag | `_box2d`, `_body2d`, `_joints2d`, `_draw2d` |
| `_body2d.py` | `Body`: shapes, pose/velocity in pixels, push/thrust/twist, material, layers | `_box2d` |
| `_joints2d.py` | joint wrappers; degrees clockwise, sign flips | `_box2d` |
| `_draw2d.py` | bodies and joints → funground calls | `funground` |
| `_box2d.py` | **only box2d importer**; `Engine` + free functions on native bodies/joints | `box2d` |
| `three/_world3d.py` | `World`, `Body`, `Joint`, `Eye`; the engine-neutral description; rebuilds; events; `frame()` | `_mujoco`, `_scene`, `_render`, `_mesh`, `_math`, `funground`, `numpy` |
| `three/_mujoco.py` | **only mujoco importer**; description → `MjSpec` → model; state access | `mujoco`, `numpy` |
| `three/_scene.py` | 3D IR dataclasses | `_mesh` |
| `three/_mesh.py` | `Mesh` with content key; unit primitives, capsule, floor tiles; `from_manifold` | `numpy` |
| `three/_render.py` | projection renderer | `funground`, `numpy` |
| `three/_math.py` | quaternions (w, x, y, z), Euler x→y→z degrees, poses | `numpy` |
| `learn/_env.py`, `_spaces.py`, `_envs.py`, `_learners.py` | RL core | pure Python (+ the worlds) |
| `learn/_gym.py` | Gymnasium wrapper | `gymnasium`, `numpy` (lazily) |
| `learn/_play.py` | running an environment inside a sketch | `funground` |

## In short

- Sketch → World (learner units) → one adapter per engine → engine.
- Drawing: 2D through funground calls; 3D through a retained-mesh IR, then a numpy renderer into funground.
- Fixed 1/60 s steps from an accumulator, at most 8 per frame.
- Learning wraps any World in a Gymnasium-shaped Environment.
