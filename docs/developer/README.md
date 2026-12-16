# Developer guide

For people who change funground-physics itself: how it is built, why it is built that way, and what bit us along
the way. (Learners who *use* it start in [`docs/learn/`](../learn/).)

## Reading order

| # | Page | Read it to learn |
|---|---|---|
| 1 | [architecture.md](architecture.md) | the layers, the modules, and what happens in one frame |
| 2 | [../adr/](../adr/README.md) | the decision records (ADRs), each with its reasons and the alternatives; [decisions.md](decisions.md) is the summary |
| 3 | [implementation_notes.md](implementation_notes.md) | how each subsystem works inside, and the traps found while building it |
| 4 | [testing.md](testing.md) | how to run and extend the tests, the determinism checks, the recording tool |
| 5 | [wasm.md](wasm.md) | building the engines for the browser (Pyodide) and checking them |
| 6 | [browser.md](browser.md) | 3D in the browser: the worker, the wire messages, the three.js viewer, and their limits |
| 7 | [mujoco_pyodide_spike.md](mujoco_pyodide_spike.md) | the MuJoCo-for-Pyodide experiment (written by the spike) |
| 8 | [roadmap.md](roadmap.md) | open questions and what to do next |

The earlier research, written before most of the code, is in [`../investigation.md`](../investigation.md)
(Deliverable A: where physics plugs into funground, versions, the first browser build, the 3D engine survey).

## The package in one picture

```
 funground_physics/
 ├── __init__.py          World, Body, Hit, the joint classes          ─┐
 ├── _world2d.py          the 2D World (pixels, degrees, y down)        │  2D
 ├── _body2d.py           Body                                          │  (always installed)
 ├── _joints2d.py         Hinge, Spring, Rod, Slider, Weld, WheelJoint  │
 ├── _draw2d.py           draws bodies and joints with funground        │
 ├── _box2d.py            ◄── the ONLY module that imports box2d       ─┘
 ├── three/                                                            ─┐
 │   ├── _world3d.py      the 3D World, Body, Joint, Eye (camera)       │  3D
 │   ├── _scene.py        the 3D scene IR: Camera, Light, Instance...   │  (extra: [three])
 │   ├── _mesh.py         Mesh (content-hashed), primitives, Manifold   │
 │   ├── _render.py       projection renderer: IR → f.polygon           │
 │   ├── _wire.py         the IR as wire messages, for other renderers   │
 │   ├── _pieces.py       dented solids split into boxes (voxels)       │
 │   ├── _math.py         quaternions, Euler angles, poses              │
 │   └── _mujoco.py       ◄── the ONLY module that imports mujoco      ─┘
 ├── learn/                                                            ─┐
     ├── _env.py          Environment (Gymnasium-shaped)                │  learning
     ├── _spaces.py       Box, Discrete (no numpy)                      │  (no extra needed;
     ├── _envs.py         Balance, Drone, Reacher, Crawler, Reach3D     │   [learn] only for
     ├── _learners.py     LinearPolicy, CEM, hill climb, Q-learning     │   as_gymnasium)
     ├── _gym.py          as_gymnasium() wrapper (imports gymnasium)    │
     ├── _play.py         Player, play(): watch or play in a sketch     │
     └── __main__.py      python -m funground_physics.learn NAME        ─┘
```

## Jargon used across these pages

| Word | Meaning here |
|---|---|
| **IR** (intermediate representation) | plain data that describes what to draw, which a *renderer* then turns into pixels. funground's 2D IR is a list of frozen "draw ops"; ours for 3D is in `three/_scene.py`. |
| **provider / adapter** | the one module that talks to an outside library (Box2D, MuJoCo). Everything else talks to it. |
| **fixed time step** | the simulation always moves forward by the same small time (1/60 s), however long a frame took. |
| **Pyodide / WASM** | Pyodide is Python compiled to WebAssembly (WASM), the browser's portable machine code. It is how funground runs in a web page. |
| **wheel** | a built Python package file (`.whl`). A "Pyodide wheel" is one compiled for WebAssembly. |
| **determinism** | the same inputs give exactly the same result, bit for bit. Checked with `state_hash`. |
| **RL** (reinforcement learning) | learning by trial and reward: an *agent* acts in an *environment*, gets a *reward*, and improves. |

## In short

- Three layers: 2D (Box2D), 3D (MuJoCo), learning (engine-agnostic).
- One importer per engine; drawing always goes through funground.
- Start with architecture, then decisions; the rest is reference.
