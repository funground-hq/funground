# Sprint 1: build 2D, 3D and learning

| | |
|---|---|
| Dates | 2026-12-14 – 2026-12-15 |
| Goal | A working physics engine for 2D and 3D that also serves games and reinforcement learning, with learner and developer docs |
| Status | **closed**. Recorded after the fact: this sprint ran before the process existed, so its stories had no estimates and were written up afterwards |

## Stories

| Story | What | Epic | Evidence |
|---|---|---|---|
| FP-1 | Investigation: where physics plugs into FunGround, versions, browser, 3D options ([investigation.md](../investigation.md)) | E1, E4 | doc |
| FP-2 | 2D prototype on Box2D v3, and its Pyodide wheel (424 KB, bit-identical to native) | E1, E4 | `wasm/`, smoke test |
| FP-3 | 2D API: shapes, materials, 7 joints, motors, layers, sensors, rays, events, drag, snapshots | E1 | `tests/test_world2d.py`, `test_joints_and_more.py` |
| FP-4 | Learning layer: Environment, spaces, LinearPolicy, CEM, hill climbing, Q-learning, the player, the Gymnasium wrapper; 4 environments | E3 | `tests/test_learn.py` (includes Gymnasium's `check_env`) |
| FP-5 | 3D: engine-neutral description → MuJoCo; the scene IR; the numpy renderer; Manifold solids | E2 | `tests/test_three.py` |
| FP-6 | Reach3D, a 3D learning environment | E3 | parametrised learning tests |
| FP-7 | 19 graded examples, each recorded headless | E6 | `tests/test_examples.py`, `docs/images/` |
| FP-8 | Learner's guide, 6 chapters and a glossary | E6 | `docs/learn/` |
| FP-9 | Developer docs: architecture, decisions, notes, testing, WASM, roadmap | E7 | `docs/developer/` |
| FP-10 | Spike: MuJoCo's Python bindings in Pyodide. **Go**: bit-identical, ≈ 1.65 MB Brotli | E4 | [spike report](../developer/mujoco_pyodide_spike.md) |
| FP-11 | 3D mouse drag | E2 | `test_a_body_can_be_dragged_with_the_mouse` |
| FP-12 | Fix: joint angles count from where the bodies started (Box2D `reference_angle`) | E1 | `test_a_hinge_counts_its_angle_from_where_it_started` |
| FP-13 | Fix: Box2D's 128-world limit (`World.close()`, environments close old worlds) | E1, E3 | `test_many_worlds_one_after_another` |
| FP-14 | Fix: the 3D `state_hash` is stable across runs | E2 | — |

## Review

- 10 commits; 128 tests pass in about 16 s.
- Learning results: Balance goes from 9–40 to 500 (perfect) in about 3 s. The lander lands 20 times in 20.
  Reach3D goes from −267 to about −100; a hand-written controller gets −41.
- In the browser: Box2D and the learning layer run in Pyodide, and CEM learns Balance there in 8.4 s.
  MuJoCo's wheel builds and matches native.

## Retrospective

- **Keep:** recording every example to a picture and looking at it. That is how the hinge reference-angle
  bug and the pinball layout were caught. Keep running the browser smoke test too: it caught the 128-world
  limit, which never showed up on the desktop.
- **Change:** decisions were written after the code. From Sprint 2, write the ADR when the decision is made.
- **Try:** acceptance criteria before code, so "done" is not judged by feel.
