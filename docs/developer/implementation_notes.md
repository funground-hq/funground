# Implementation notes

How each part works inside, and the traps we fell into (so you don't). Each trap is written as
**symptom → cause → fix**.

## 1. The 2D world

### Bodies and shapes

`World.ball/box/polygon/capsule/line/ground` all go through `World._new`, which makes a native body of kind
`"dynamic"`, `"static"` (`fixed=True`) or `"kinematic"` (`scripted=True`), then `Body.add_*` adds shapes. Each
`add_*` also appends a record to `body.parts` **in pixels**, which is what `_draw2d` draws; the drawing never
asks Box2D for shape geometry. A body with several `add_*` calls is one rigid *compound* body.

Limits inherited from Box2D: a polygon is convex with at most 8 points (`MAX_POLYGON_POINTS`); a chain needs 4
points (handled in `add_ground`).

Native bodies map back to `Body` objects through `World._by_native` (keyed by `id(native)`). This relies on
box2d-python returning the *same* Python object in events that was built: it does (identity is preserved), and
`_box2d.py`'s docstring records the dependency.

### Collision layers

Layers are names mapped to bits (`default` is bit 1; at most 64). `ignore(a, b)` stores the pair; every body's
filter is recomputed (`category` = its layer bit, `mask` = all bits except ignored partners). Box2D collides
two shapes when each one's category is in the other's mask.

### Events

After each step `_box2d.touches_begun()` (contact *begin* events) and `sensed_begun()` (sensor overlap begins)
are mapped to Body pairs, appended to the frame's lists, and passed to `on_touch` / `on_sense`. Sensors have
`enable_contact_events` off (they never block) and sensor events on.

### The mouse

`World.drag(x, y, pressed)` makes a Box2D *mouse joint* (a soft spring pulling a body towards a target) on the
dynamic body under the pointer, moves its target while pressed, and removes it on release. Its force is
`strength × mass`, so light and heavy bodies feel alike.

### Smooth drawing (FP-23, ADR-0021, DD-001)

`World._step()` records each moving body's Box2D pose before stepping (`_previous`). `update()` ends by setting
`_alpha = waiting / step_size`, and a hand `step()` sets it to 1. `drawn_position(body)` blends the two poses,
taking the angle the shorter way round. `_draw2d.draw_body` draws at that pose. Any jump made by code clears
the body's previous pose: `move_to`, the `x`/`y`/`angle` setters, `reset` and `restore`. The 3D world does the
same with copies of MuJoCo's `geom_xpos` and `geom_xmat`, and clears them whenever the model is rebuilt.

### Traps

| Symptom | Cause | Fix |
|---|---|---|
| A hinge motor turned the wrong way; limits were mirrored | Box2D angles are anticlockwise in y-up; ours clockwise in y-down. Also Box2D measures the angle of `body_b` relative to `body_a`. | `World.hinge` passes `(b, a)` to Box2D (the base first), negates speeds and targets (`-radians`), and swaps-and-negates limits (`lower = -high`, `upper = -low`). `Hinge.angle` negates back. Tested by `test_a_hinge_motor_turns_clockwise_for_a_positive_speed`. |
| A ball fell straight through `ground(points)` | Box2D v3 chains are one-sided; the points ran the wrong way | `Body.add_ground` reorders points (D6): open chain right-to-left in y-up = solid from above; loop clockwise = holds inside (signed area < 0). |
| A body held up by `thrust` stayed floating after the thrust stopped | Held still, Box2D put it to sleep; a sleeping body ignores gravity until woken | `Body._clear_pending` wakes a dynamic body whenever it had pending thrust or twist. |
| A flipper hinged while tilted 25° rested at 3°; its limits counted from level; a weld snapped two turned bodies level | Box2D's `reference_angle` (b's angle less a's at rest) defaults to 0 | `Engine.hinge`, `slider` and `weld` pass `reference_angle` = the bodies' current relative angle, so a joint's angle, limits and targets count from how the bodies were when joined. Tested by `test_a_hinge_counts_its_angle_from_where_it_started`. |
| In Pyodide, training died with `DestroyedError` after 128 episodes | Box2D keeps at most 128 worlds; the 129th is silently invalid. Old worlds are only freed by the cycle collector (a world and its bodies refer to each other), which had not run | `World.close()`; `Environment.reset()` closes the previous world; `Engine.__init__` runs `gc.collect()` and retries, then raises a clear error. Tested by `test_many_worlds_one_after_another`. |
| A loop of `thrust()` + `world.step()` sped bodies up 15× too much | pending thrust and twist were cleared only by `update()`, so each hand step added to the last | `step()` is now a public wrapper: it runs `_step()` then clears pending; `update()` calls `_step()` for each step of the frame and clears once (FP-22). |
| 3D `twist` meant different things for different shapes | it used mass × 0.01 m² in place of the inertia | `_mujoco.inertia()` gives the world-frame inertia `R·diag(I)·Rᵀ`; torque = inertia × angular acceleration (FP-22). |
| Changing gravity did nothing to resting bodies | They were asleep | `Engine.set_gravity` wakes every non-static body. |
| `body.type == BodyType.STATIC` never true | the binding returns strings (`'static'`) | compare strings. |
| `world.state_hash()` crashed | in the binding, `state_hash` is a property, not a method | `Engine.state_hash` reads the property; `World.state_hash()` stays a method for learners. |
| Recording a sketch gave slow motion | headless funground sets `f.delta_time` to the real (microsecond) frame time | `tools/record_example.py` patches `World.update` to 1/60 s; reported upstream as a question. |
| Tests assumed `update(0.5)` = 30 steps | the accumulator caps at 8 steps | tests loop frames instead. |

## 2. The 3D world

### The description and the rebuild

```
 learner calls                World3D keeps                    _mujoco.build() makes
 ─────────────                ─────────────                    ─────────────────────
 world.ball(...)        ──►   Body(kind, start pose)    ──┐     MjSpec
 body.add_box(...)      ──►     Part(kind, size, pose,    │       worldbody
 world.hinge(a, b, ...) ──►       colour, material, mesh) ├──►      ├─ ground geoms
                              Joint(kind, a, b, point,    │         ├─ body b<id> [freejoint | mocap]
 (sets _dirty = True)           axis, limits, motor...)  ─┘         │    ├─ geoms g<id>_<k>
                                                                    │    └─ body (child) + joint j<id>
 first step / read     ──►    _ensure(): if dirty, _rebuild()       └─ actuators a<id>
```

`build()` first finds each body's parent: a joint's `a` hangs from its `b` (None = the world). A body joined
twice raises an error (no loops). Bodies are then added recursively, each with a pose *relative to its
parent* (`pose_mul(pose_inverse(parent), own)`). A body with no joint gets a *freejoint* (6 degrees of
freedom), a scripted body becomes *mocap*, a welded body gets no joint at all (it is simply rigidly inside its
parent). Joint point and axis are converted to the child's frame.

`_rebuild()` saves free bodies' pose and velocity and every joint's (position, speed) from the old model,
compiles, writes them back, re-applies motor controls and the clock, and calls `mj_forward`.

Model options: `timestep = step_size / substeps` (8 substeps by default: 1/480 s), the `implicitfast`
integrator (stable with stiff servos and damping), radians internally (`compiler.degree = False`).

### Actuators

| `motor=` | MuJoCo actuator | `target` means | control written |
|---|---|---|---|
| `"speed"` | velocity servo, `kv = strength × 20` | degrees/s (m/s for sliders) | radians/s |
| `"angle"` | position servo, `kp = strength × 20`, `dampratio = 1` | degrees (m) | radians |
| `"torque"` | plain motor, `ctrlrange = ±strength` | N·m (N) | clamped value |

All have `forcerange = ±strength` (D10).

### Contacts and touches

MuJoCo lists current contacts (pairs of geoms), not begin events. `geom_owner` maps a geom to its Body (or
None for the ground). Each step the set of touching Body pairs is compared with the previous step's; new
pairs are the "begun" touches, ordered by body id, with the ground reported as the `GROUND` marker.

### Drawing

`World.frame()` emits the floor as two tile meshes (light and dark squares, layer 0), then one Instance per
visible geom using the *compiled* geom's size, position and rotation matrix (`geom_xpos`, `geom_xmat`), plus a
blob `Shadow` under each non-fixed geom (radius grows and darkness fades with height), plus joint axes as
`Segment`s when `show_joints` is on. Mesh geoms are drawn from MuJoCo's compiled vertices (MuJoCo moves a
mesh to its centre of mass, so the original mesh would be offset), cached per model.

### Dented solids (FP-40, DD-003)

`world.mesh(..., collide="pieces")` gives the body one drawn, non-colliding mesh part (`Part.collide=False`:
`contype = conaffinity = 0`, density 0, geom group 1) and one hidden box part per piece (`Part.visible=False`).
`frame()` skips hidden parts, so renderers and the wire format see only the real shape.

`_pieces.box_pieces` makes the boxes:

```
 grid: cell = longest side / detail      parity along z per column          greedy merge, fixed order
 ┌┬┬┬┬┬┐                                 crossings below a cell's centre:   x first, then y rows,
 ├┼┼┼┼┼┤  columns nudged by ~1e-4 cell   odd → inside                       then z layers
 └┴┴┴┴┴┘  so a ray never runs along an   (np.add.at into a parity array,
          edge or through a vertex        then a cumulative sum along z)
```

- **Cost:** 3–8 ms for a cup of 250 triangles and 21 ms for a ring of 1280 natively; 14 ms for a square cup
  in Pyodide. It is cached by (mesh key, detail, most), so rebuilds do not repeat it. It adds no measurable step
  cost: a cup of 45 boxes holding 9 balls steps in 0.26 ms against 0.25 ms as a hull. MuJoCo's broad phase
  only tests the boxes near a ball.
- **The same everywhere:** a fixed order and no randomness. `wasm/three_smoke.mjs` checks that Pyodide gives
  the same pieces and the same `state_hash` for a ball in a cup.
- **What it cannot do:** see a wall thinner than a cell (raise `detail`); give smooth curves (steps one cell
  high); hold an open or self-crossing mesh (the parity test needs a closed surface).

### Adding and removing bodies (FP-61, DD-004, ADR-0026)

```
 change ──▶ World._changed(body)    a new body getting its parts: nothing more
                                    anything else (ground, a joint, a part on a built body): _full_change
 _ensure ──▶ _rebuild ─┬─ only free bodies added/removed, no new joints ──▶ engine.update(): edit the kept
                       │                                                    MjSpec, spec.recompile(model, data)
                       └─ otherwise ──▶ engine.build() + copy_state() (raw qpos/qvel slices per free body)
             both ──▶ _after_build(): time, motor controls, scripted targets, warm start cleared, mj_forward
```

- **The copy was quadratic.** `set_body_pose` and `set_body_velocity` each ran `mj_forward`, so copying N
  bodies cost 2N full forward passes. Now they take `forward=False`, and one pass runs at the end.
- **Exact copies.** Reading a pose back from `xquat` and a velocity from `mj_objectVelocity`, then setting them,
  rounded the last bits. Copying `qpos`/`qvel` slices is exact, which is what makes the two paths
  bit-identical (`test_incremental_and_full_rebuilds_agree`).
- **Names in one pass.** `_names()` reads `model.names` at `name_bodyadr` and the like: in WebAssembly,
  `model.body(name)` per body cost more than the recompile.
- `World._builds` counts both kinds of build, for tests and measurement; `World._incremental = False` turns
  the fast path off.

### Exact arithmetic (ADR-0027)

The numbers we hand to an engine come from `funground_physics/_exact.py`, not from `math.sin`/`math.cos` or
small numpy products. `cos_sin_degrees` reduces the angle exactly in degrees (`fmod`, then a multiple of 90),
turns at most 45° into radians with one multiplication, and evaluates fdlibm's kernels, which use only `+`
and `×`. The rule covers start rotations, joint axes, capsule lengths, the twist torque and the 2D slider
axis. `test_rotations_do_not_use_the_platform_trig` makes `math.sin` raise while rotations are made.

### The mouse

MuJoCo has no mouse joint, so `World.drag(sx, sy, pressed)` makes one from thrust. On press it picks the free
body under the pointer (`body_at`, a MuJoCo ray) and remembers its *depth*: its distance in front of the eye
along the camera's forward direction. Each frame the pointer's ray is cut at that depth to give a target,
and the body gets a thrust of `k·(target − position) − 2√k·velocity − gravity`: a spring with critical
damping (no overshoot) that also cancels gravity, plus a twist that calms its spin. Because it is an
acceleration, light and heavy bodies feel alike. `look_with_mouse` leaves the view alone while a body is
held, so call `drag` first.

### One thread only (FP-25)

Pyodide has no threads. MuJoCo's `rollout` and `Batch` default to one thread per CPU, so they fail there
(the spike measured this). The package must never use them, nor `threading` or `multiprocessing`: everything
steps in the calling thread. `test_nothing_asks_mujoco_for_threads` enforces the rule. To train many episodes
in parallel on a desktop, run separate processes *around* the package (for example Stable-Baselines3's
`SubprocVecEnv`), never inside it.

### Traps

| Symptom | Cause | Fix |
|---|---|---|
| A body read its old position after `move_to` or a step | MuJoCo's derived quantities (`xpos`, `xquat`, `geom_xpos`) are computed *during* a step from the state at its start, so they lag `qpos` by one step | `mj_forward` after every step, after setting a pose or velocity, after rebuild and restore. |
| Compile error setting joint damping | in MuJoCo 4, `damping` is a 3-vector (linear, then higher-order terms) | `sj.damping = [d, 0, 0]`. |
| A "strength 40" motor could not lift its arm | strength was used as a gain | strength became the force limit with stiff gains (D10). |
| Infinite recursion printing a body during a failed build | `repr` read `position`, which triggers a build, which failed and printed the body… | `Body3D.__repr__` skips the position while the model is dirty. |
| A mesh resting on the floor at z = −0.0002 | soft contacts allow tiny penetration | tolerance in the test. |
| A bouncy ball didn't bounce | MuJoCo has no restitution | `bounce_solref` (D9). |
| Faces too dark from the default camera | the light came from behind the camera | default `Light.direction = (-0.35, 0.6, -1)`: over the camera's shoulder. |
| A rebuild after adding one body took 30 ms for 80 bodies natively | the state copy ran `mj_forward` twice per body | one `mj_forward` at the end; exact `qpos`/`qvel` copies (FP-61) |
| The same scene, native and Pyodide, gave different hashes after a box was made at 63° | `math.cos` (glibc vs musl) differs in the last bit | `_exact.cos_sin_degrees` from `+` and `×` only (ADR-0027) |
| funground refused `stroke_width(0.5)` | funground requires stroke widths ≥ 1 | the renderer strokes each triangle in its own colour at width 1, which also hides hairline seams. |

## 3. The learning layer

- `Environment.step` clips a Box action (or validates a Discrete one), then for each of `frame_skip` (2)
  physics steps calls `act(action)`, `world.step()` and clears pending forces. So `act` is called every physics
  step and thrusts work exactly as in a sketch. The agent therefore decides 30 times a simulated second.
- `reset(seed)` reseeds `self.random`, makes a fresh world (`make_world()`), and calls `build`. Without a seed
  after a previous seed, the same seed is reused (episodes repeat until reseeded); with none ever given, it is
  seeded from the OS.
- `LinearPolicy` has `(observation_size + 1) × actions` weights (the +1 is the bias). Continuous actions are
  squashed into range with `tanh` (`low + (tanh(sum) + 1) / 2 × (high − low)`); discrete take the largest sum.
- `cross_entropy` samples `population` weight vectors from per-weight Gaussians, keeps the `elite`, refits mean
  and spread, and adds *decaying extra noise* (`spread × 0.5`, falling to 0 by the last generation, plus 0.02).
  Without it, the discrete Balance search collapsed early (283 in training, 59 on new seeds); with it, unseen
  seeds scored 466–500.
- Each generation evaluates on the same seeds (`1000 + 7g`), so candidates are compared fairly.
- `QTable` cuts each observation into `bins` between ±`limit`; situations are tuples, values are created on
  first sight.

## 4. Speeds measured (Linux x64, one core)

| What | Time |
|---|---|
| Box2D step, 20 balls | 0.008 ms native, 0.034 ms in WebAssembly |
| 2D environment step (2 physics steps + observe) | 0.1–0.15 ms |
| Reach3D environment step | ≈ 1.2 ms |
| 3D projection render, small scene / Manifold cup + gear | ≈ 41 ms / ≈ 30 ms |

The renderer, not the physics, is the 3D bottleneck: a GPU renderer is the fix (roadmap).

## In short

- 2D: shapes kept in pixels for drawing; sign flips concentrated in the World and joints; wake bodies often.
- 3D: description → MjSpec on demand; `mj_forward` after anything that changes state.
- Learning: act every physics step; CEM needs extra early noise.
