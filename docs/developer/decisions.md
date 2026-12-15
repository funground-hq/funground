# Design decisions

Each record says what problem we faced (**context**), what we chose (**decision**), what that costs or gives
(**consequences**), and what else we considered (**alternatives**). The user said design decisions are open for
discussion: these are proposals with reasons, not settled law. Change a record when you change the decision.

| # | Decision | Area |
|---|---|---|
| D1 | Learner units in 2D: pixels with a scale, y down, degrees clockwise | 2D |
| D2 | Learner units in 3D: metres, z up, degrees | 3D |
| D3 | Fixed time step with an accumulator, at most 8 steps a frame | both |
| D4 | One module imports each engine (the provider boundary) | both |
| D5 | Box2D v3 through box2d-python, pinned to a release candidate | 2D |
| D6 | `ground()` chooses the chain direction for the learner | 2D |
| D7 | 3D keeps an engine-neutral description; the MuJoCo model is rebuilt from it lazily | 3D |
| D8 | A 3D scene IR with retained, content-hashed meshes | 3D |
| D9 | 3D bounce is mapped onto MuJoCo's soft contacts | 3D |
| D10 | Motor `strength` means the force/torque limit | both |
| D11 | 3D meshes collide as their convex hull | 3D |
| D12 | Scripted 3D bodies are MuJoCo mocap bodies | 3D |
| D13 | `push` changes velocity; `thrust` accelerates for one frame; both ignore mass | both |
| D14 | No numpy in the 2D and learning core | 2D, learn |
| D15 | Built-in learners are tiny, pure-Python, linear | learn |
| D16 | Environments are Gymnasium-shaped, not Gymnasium-dependent | learn |
| D17 | Determinism is a feature, checked with `state_hash` | both |
| D18 | A separate distribution, `funground-physics` | packaging |

---

### D1. 2D units: pixels, y down, degrees clockwise

**Context.** Box2D works in metres, kilograms, radians, y up, and is tuned for objects from about 0.1 m to
10 m. A funground sketch works in pixels, y down, and `f.rotate` takes degrees clockwise on screen.

**Decision.** The learner speaks funground. `World(scale=50)` means 50 pixels make one metre, so a 30 px ball is
0.6 m (in Box2D's sweet spot). Gravity stays in m/s² (9.8 is Earth) because that number means something real.
Speeds are pixels a second, angles degrees clockwise, spin degrees a second clockwise.

**Consequences.** Every conversion lives in `_world2d.py` / `_body2d.py` / `_joints2d.py` (`_point_m`,
`_point_px`, sign flips). Two sign flips stack in places (y and angle), which is a source of bugs: see the hinge
notes in implementation_notes.md. Masses are in kg (area in m² × density), so a learner meets metres there.

**Alternatives.** Expose metres (honest, but every sketch needs conversions); scale = 1 (pixels as metres, which
puts ordinary objects at 30–600 "metres", where Box2D behaves badly).

### D2. 3D units: metres, z up, degrees

**Context.** 3D has no pixel. MuJoCo, 3D printing (and Manifold, STL, 3MF) all use z up.

**Decision.** Metres, kilograms, seconds; z up, ground at z = 0; rotations as (around x, around y, around z) in
degrees, applied x then y then z; the camera is an `Eye` described as people do (target, distance, around, above).

**Consequences.** A printed part modelled in millimetres needs scaling by 0.001. 2D and 3D units differ, which
is honest: they are different worlds.

**Alternatives.** y up (three.js, glTF): it would match the browser renderer but fight MuJoCo and printing.
A renderer converts axes cheaply; physics should not.

### D3. Fixed step, accumulator, at most 8 steps a frame

**Context.** Physics engines are stable and reproducible only with a fixed time step; frames are not regular.

**Decision.** `update()` adds `f.delta_time × speed` to an accumulator and takes as many `step_size` (1/60 s)
steps as fit; the remainder waits. The accumulator is capped at `MAX_STEPS_PER_UPDATE` (8) steps, so a long
pause (a dragged window, a background tab) is dropped, not replayed in a burst. `step()` takes exactly one step,
paused or not, for stepping frame by frame. `running = False` pauses; `speed` gives slow motion.

**Consequences.** Results depend only on the number of steps, not on frame rate. At under 7.5 fps the
simulation runs slower than real time (by design). Sub-step interpolation for drawing is not done (a possible
smoothing improvement on 144 Hz screens).

**Alternatives.** Variable step (`step(delta_time)`): simple, but non-deterministic and unstable when a frame
is slow.

### D4. The provider boundary

**Context.** funground's rule: one module imports each backend library.

**Decision.** `_box2d.py` is the only `import box2d`; `three/_mujoco.py` the only `import mujoco`. They expose
functions in the engine's units; the World never reads a native object's attributes itself. `world.native` and
`body.native` remain as an *escape hatch* (deliberate access to the engine for what the API lacks).

**Consequences.** Swapping an engine is one file. Tests grep the package to enforce it.

**Alternatives.** Subclassing the binding's classes: less code, but the binding's API would leak everywhere.

### D5. Box2D v3 via box2d-python 3.2.0rc1

**Context.** Box2D v3 (2024) is a rewrite: faster, deterministic across platforms, with a different API from
v2 tutorials. The stable box2d-python 0.1.2 lacked Python 3.14 and several platforms.

**Decision.** Pin `box2d-python==3.2.0rc1` (a release candidate) on purpose; move to 3.2.0 when released. It is
one *abi3* wheel per platform (one build serves every Python ≥ 3.12) and uses cffi, which Pyodide ships.

**Consequences.** `requires-python >= 3.12` (funground itself allows 3.11). A prerelease pin must be revisited.

**Alternatives.** pybox2d (Box2D v2, unmaintained); our own binding (more work, no gain yet).

### D6. `ground()` chooses the chain direction

**Context.** Box2D v3 chains are *one-sided*: they collide only from one side, decided by the order of the
points. A learner should not need to know which.

**Decision.** `world.ground(points)` reorders the points: an open line is solid seen from above (`flip=True`:
from below, a ceiling); a loop keeps bodies inside (`inside=False`: outside). In Box2D's y-up frame, an open chain
is solid from above when its points run right to left, and a loop holds bodies in when it is clockwise. Two
points become a plain segment; three get a midpoint (chains need four).

**Consequences.** Drawing order of points no longer matters. Very steep or overhanging open grounds may still
surprise (they are one-sided by nature).

**Alternatives.** Two-sided segments for every edge (bodies snag on the joins: the reason chains exist).

### D7. 3D: an engine-neutral description, rebuilt lazily

**Context.** MuJoCo compiles a whole model at once, with bodies in a tree (each child inside its parent, joined
by its joint). Learners add bodies and joints in any order, at any time.

**Decision.** The 3D World keeps its own description (Body, Part, Joint). `_mujoco.build()` turns it into an
`MjSpec` and compiles a fresh model the first time it is needed and after any change (`_dirty`). A rebuild carries
over free bodies' poses and velocities, joint angles and speeds, motor targets and the clock.

**Consequences.** Adding a body mid-simulation works and is invisible to the learner, but costs a compile
(milliseconds for small scenes). Joints must form a forest: each body hangs from one parent, so no closed loops;
the first body of a joint must be free. Snapshots are tied to one model and refuse to restore across a rebuild.

**Alternatives.** `spec.recompile` (keeps state itself, but couples the World to MjSpec objects); MJCF XML
strings (slower, harder to read).

### D8. The 3D scene IR

**Context.** funground's 2D strength is a renderer-independent IR. 3D renderers vary more (numpy, three.js,
GPU on desktop), and meshes are too big to resend every frame.

**Decision.** `Scene.meshes` holds `Mesh`es keyed by a content hash (sha1 of float32 vertices + int32
triangles, 16 hex chars); `Frame.ops` holds small frozen dataclasses: `Camera`, `Light`, `Instance` (mesh key,
position, 3×3 row-major rotation, scale, colour, id, outline, layer), `Segment`, `Shadow`. Primitives are unit
meshes scaled per instance. The reference renderer draws into funground's 2D IR.

**Consequences.** Any renderer that can cache meshes by key can draw a frame cheaply; Manifold solids and
physics bodies end up in the same form. The IR is proposed to be shared with the Manifold session (not yet
agreed).

**Alternatives.** glTF scene per frame (too heavy); MuJoCo's own renderer (OpenGL, not in the browser via
Pyodide, and ties drawing to the engine).

### D9. Bounce on MuJoCo's soft contacts

**Context.** MuJoCo has no restitution coefficient; a contact is a stiff spring with damping (`solref`).

**Decision.** For `bounce > 0`, set `solref = [-20000, -50·(−ln bounce)]` (negative values mean direct
stiffness and damping) and a hard `solimp = [0.99, 0.99, 0.001, 0.5, 2]`. Measured: rebound speed ≈
exp(−damping / 50), so `bounce` ≈ the fraction of speed returned, like Box2D's restitution.

**Consequences.** Approximate, measured empirically; it depends on the time step. Documented as "roughly".

### D10. Motor strength = the force/torque limit

**Context.** Box2D motors have a target speed and a *maximum torque*. MuJoCo actuators have gains.

**Decision.** In both dimensions `strength` is the most torque (N·m) or force (N) the motor may use. In 3D the
servos are stiff (`kv` or `kp` = strength × 20, critically damped for angle motors) and `forcerange` is
±strength, so the limit is what the learner feels.

**Consequences.** "Weak motor" means the same in 2D and 3D. An early version used strength as a gain, and a
"strong" motor barely moved: changed.

### D11. Meshes collide as their convex hull

**Context.** MuJoCo collides meshes as their convex hull (the shape cling film would make). A printed cup
collides as if full.

**Decision.** Accept it, document it ("split a dented shape into convex pieces"), draw the true mesh.

**Alternatives.** Convex decomposition (CoACD/V-HACD), MuJoCo SDF plugins, or Rapier (concave triangle
meshes): see the roadmap.

### D12. Scripted 3D bodies are mocap bodies

**Context.** Games need bodies moved by code that push others but are not pushed (a moving platform, a target).
Box2D calls them kinematic. MuJoCo's equivalent is a *mocap* body (motion-capture: its pose is set from data).

**Decision.** `scripted=True` makes a mocap body; `move_to` writes `mocap_pos/quat`.

### D13. push, thrust, twist

**Decision.** `push(v)` changes velocity at once by v, whatever the mass (an impulse of mass × v): a jump.
`thrust(a)` accelerates by a during this frame's update only (a force of mass × a every step); call it every
frame it should act: an engine, wind. `twist` is thrust for rotation. Mass never matters to the learner's numbers,
so "jump 300 px/s" means the same for a pebble and a boulder.

**Consequences.** Pending thrust is cleared at the end of `update()`; it must wake the body (see notes). In 3D,
`twist` uses mass × 0.01 m² instead of the true inertia (a simplification).

### D14. No numpy in the 2D and learning core

**Context.** numpy exists in Pyodide, but it is a large download for a phone, and the 2D world has no use for it.

**Decision.** `funground_physics` (2D) and `learn` (spaces, environments, learners) are plain Python. numpy is
required only by `three` and by `as_gymnasium()`.

### D15. Tiny pure-Python learners

**Context.** The goal is a learner *watching* a machine learn, in the browser too, and being able to read how.

**Decision.** `LinearPolicy` (weights · observation + bias, discrete = argmax, continuous = squashed) trained by
black-box search (random search, hill climbing, the cross-entropy method with decaying extra noise), plus
tabular Q-learning. Each is a few dozen lines.

**Consequences.** Good on Balance, Drone, Reacher, Crawler; weak on harder tasks (Reach3D) where a real library
via `as_gymnasium()` is the answer. Observations are designed so a linear policy can work (e.g. Reach3D gives
"turn / reach / climb to target" rather than raw x, y, z).

### D16. Gymnasium-shaped, not Gymnasium-dependent

**Decision.** `reset(seed) → (obs, info)` and `step(a) → (obs, reward, terminated, truncated, info)`, with own
`Box`/`Discrete`; `as_gymnasium()` wraps lazily. Gymnasium's `check_env` passes in the tests.

### D17. Determinism

**Decision.** Same scene + same steps ⇒ same result, checked by `world.state_hash()`. Box2D v3's hash matched
bit for bit between native Linux and WebAssembly. Environments reseed and rebuild on reset.

**Consequences.** Tests can compare runs and platforms. The 3D hash is a BLAKE2b digest of MuJoCo's
positions and velocities (not Python's `hash()`, which is salted per process), so it too compares across runs.

### D18. A separate distribution

**Decision.** `funground-physics` is its own package (like `funground-ml`), LGPL-2.1-only like funground, with
extras `[three]` and `[learn]`. A stub in funground (`from funground import physics`) is a later, maintainer's
decision.

## In short

- Learners get their own units; engines get theirs; one adapter translates.
- Time advances in fixed 1/60 s steps; at most 8 per frame.
- 3D is described engine-neutrally and compiled into MuJoCo on demand.
- The 3D IR retains meshes by content hash and sends small per-frame ops.
- Learning is Gymnasium-shaped, numpy-free, and small enough to read.
