# Testing

## Running the tests

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"          # pytest, pillow, gymnasium, numpy, mujoco-core, manifold3d
pip install -e ../funground      # a funground checkout, if not from PyPI
pytest                           # pyproject sets testpaths = tests and -q
pytest tests/test_world2d.py -k hinge     # one file, matching tests
```

Tests run **headless**: each file sets `FUNGROUND_HEADLESS=1` before importing funground, so drawing tests
render to images without a window. 3D tests are skipped when MuJoCo is not installed
(`pytest.importorskip("mujoco")`), and Manifold and Gymnasium tests likewise skip without their packages, so the
2D suite runs with only the base dependencies.

## What each file covers

| File | Covers |
|---|---|
| `tests/test_world2d.py` | the 2D world basics: falling under gravity, unit round-trips, the fixed step and its 8-step cap, pause and manual stepping, `speed`, `reset`, determinism (`state_hash` of two identical runs), touches, `body_at`, `push` in px/s, `remove`, size checks, drawing is ordinary funground drawing, **the provider boundary** (only `_box2d.py` imports box2d, checked by parsing every module with `ast`) |
| `tests/test_joints_and_more.py` | every joint (hinge motors and their clockwise sign, limits, pendulum, spring, rope, slider, car wheels, weld), joint removal with bodies, thrust vs gravity for any mass, twist, gravity changes, materials, gravity scale, polygon checks, compound bodies, ground chains (open, loop in/out, flipped ceiling), layers, sensors, `on_touch`, rays, `bodies_in`, mouse drag, snapshot/restore, explode, scripted bodies, drawing everything |
| `tests/test_learn.py` | spaces; **every environment** (parametrised over `ENVIRONMENTS`) follows the Gymnasium shape and gives the same episode for the same seed; truncation at `max_steps`; bad actions refused; Balance solvable by a hand rule; `LinearPolicy` shapes and save/load; learners beat doing nothing; CEM learns Balance; Q-learning fills its table; `Player` runs inside a sketch; keyboard and random players; `as_gymnasium()` passes Gymnasium's `check_env` |
| `tests/test_three.py` | rotations round-trip; primitive meshes are closed and face outwards; mesh validation; a ball falls and rests; bounce; boxes, capsules, cylinders and meshes settle; speed and angle motors; limits; a hanging chain; adding a body later keeps others moving (rebuild carries state); push/thrust/move; touches and `on_touch`; scripted bodies; reset and snapshots; determinism within a process; ray picking; the frame is plain data; drawing a world and a bare frame; Manifold solids become bodies; **the provider boundary** for mujoco |

## Kinds of check, and why

```
 behaviour checks         "a ball dropped from rest falls ½·g·t²"     physics + units are right
 sign/unit checks         "a positive motor speed turns clockwise"    the conversions are right
 determinism checks       two runs → same state_hash                  nothing depends on time or order
 boundary checks          ast-parse every module for imports          the architecture holds
 shape checks             Gymnasium check_env, spaces contain obs     interoperability
 learning checks          trained policy beats zero policy            the learners actually learn
 drawing smoke checks     draw to a PNG without error                 drawing paths run headless
```

Physics results are compared with tolerances (`pytest.approx`), never exactly: a different Box2D version may
move a ball by a hair. Determinism checks are the exception: they compare two runs **in the same process and
version**, which must agree exactly. (`pytest.approx` cannot compare nested tuples; flatten them first.)

Learning tests use small budgets and fixed seeds, so they are quick (seconds) and stable.

## Adding a test

- Drive time with `world.update(1 / 60)` in a loop, or `world.step()`. Do not rely on `update(big_number)`:
  it is capped at 8 steps.
- For a new environment, register it in `ENVIRONMENTS`; the parametrised Gymnasium-shape and same-seed tests
  then cover it automatically. Add a "solvable" test (a hand-written policy that scores well) if you can: it
  proves the observation carries what the task needs.
- Anything that imports an engine must live in the adapter, or the boundary test fails.

## Looking at changes: the recording tool

```bash
python tools/record_example.py examples/bouncing_balls.py out.gif 5
```

It runs an example headless for N seconds and writes a GIF using funground's `save_gif`. Headless funground
reports the real frame time as `f.delta_time` (microseconds), which would record in slow motion, so the tool
patches `World.update` to advance 1/60 s a frame. It is for eyes, not for tests: GIFs are not compared.
(It currently patches the 2D `funground_physics.World` only; a 3D example needs the same patch on
`funground_physics.three.World`.)

## The WebAssembly smoke test

```bash
node wasm/smoke.mjs PYODIDE_DIR dist/box2d_python-3.2.0rc1-cp314-cp314-pyemscripten_2026_0_wasm32.whl .
```

Under Node, it boots Pyodide, loads `cffi`, unpacks the Box2D wheel, copies the
`funground_physics/*.py` and `funground_physics/learn/*.py` files in, replaces funground with a stand-in that records drawing calls, then drops 20
balls into a box for 10 simulated seconds. Then it trains `Balance` with CEM. It prints JSON: the Box2D
version, threads, touches, whether everything settled, ms per step, circles drawn, `state_hash`, the CEM
score and time, and boot and load times. It exits non-zero in four cases: the balls did not settle, nothing
touched, the number of circles drawn was not exactly 20, or CEM scored under 400. `wasm/mujoco_smoke.mjs`
does the same for the MuJoCo wheel. Compare its `hash` with the same scene run
natively to check cross-platform determinism. See [wasm.md](wasm.md).

## In short

- `pip install -e ".[dev]"`, then `pytest`; 3D/Manifold/Gymnasium tests skip without their packages.
- Behaviour, sign, determinism, boundary, shape, learning and drawing checks.
- New environments are tested automatically once registered.
- `tools/record_example.py` for GIFs; `wasm/smoke.mjs` for the browser build.
