# Design decisions

> **Moved.** Each decision is now its own file in [`docs/adr/`](../adr/), with a status: ADR-0001 to
> ADR-0018 are D1 to D18 below, in the same order. New decisions go there, not here. This page keeps the
> summary table and the short version.

Each record says what problem we faced (**context**), what we chose (**decision**), what that costs or gives
(**consequences**), and what else we considered (**alternatives**). Design decisions are open for
discussion: these are proposals with reasons, not settled law. Change a record when you change the decision.

| # | Decision | Area |
|---|---|---|
| [D1](../adr/0001-2d-units-pixels-y-down-degrees-clockwise.md) | Learner units in 2D: pixels with a scale, y down, degrees clockwise | 2D |
| [D2](../adr/0002-3d-units-metres-z-up-degrees.md) | Learner units in 3D: metres, z up, degrees | 3D |
| [D3](../adr/0003-fixed-step-accumulator-at-most-8-steps-a-frame.md) | Fixed time step with an accumulator, at most 8 steps a frame | both |
| [D4](../adr/0004-the-provider-boundary.md) | One module imports each engine (the provider boundary) | both |
| [D5](../adr/0005-box2d-v3-via-box2d-python-3-2-0rc1.md) | Box2D v3 through box2d-python, pinned to a release candidate | 2D |
| [D6](../adr/0006-ground-chooses-the-chain-direction.md) | `ground()` chooses the chain direction for the learner | 2D |
| [D7](../adr/0007-3d-an-engine-neutral-description-rebuilt-lazily.md) | 3D keeps an engine-neutral description; the MuJoCo model is rebuilt from it lazily | 3D |
| [D8](../adr/0008-the-3d-scene-ir.md) | A 3D scene IR with retained, content-hashed meshes | 3D |
| [D9](../adr/0009-bounce-on-mujoco-s-soft-contacts.md) | 3D bounce is mapped onto MuJoCo's soft contacts | 3D |
| [D10](../adr/0010-motor-strength-the-force-torque-limit.md) | Motor `strength` means the force/torque limit | both |
| [D11](../adr/0011-meshes-collide-as-their-convex-hull.md) | 3D meshes collide as their convex hull | 3D |
| [D12](../adr/0012-scripted-3d-bodies-are-mocap-bodies.md) | Scripted 3D bodies are MuJoCo mocap bodies | 3D |
| [D13](../adr/0013-push-thrust-twist.md) | `push` changes velocity; `thrust` accelerates for one frame; both ignore mass | both |
| [D14](../adr/0014-no-numpy-in-the-2d-and-learning-core.md) | No numpy in the 2D and learning core | 2D, learn |
| [D15](../adr/0015-tiny-pure-python-learners.md) | Built-in learners are tiny, pure-Python, linear | learn |
| [D16](../adr/0016-gymnasium-shaped-not-gymnasium-dependent.md) | Environments are Gymnasium-shaped, not Gymnasium-dependent | learn |
| [D17](../adr/0017-determinism.md) | Determinism is a feature, checked with `state_hash` | both |
| [D18](../adr/0018-a-separate-distribution.md) | A separate distribution, `funground-physics` | packaging |


## In short

- Learners get their own units; engines get theirs; one adapter translates.
- Time advances in fixed 1/60 s steps; at most 8 per frame.
- 3D is described engine-neutrally and compiled into MuJoCo on demand.
- The 3D IR retains meshes by content hash and sends small per-frame ops.
- Learning is Gymnasium-shaped, numpy-free, and small enough to read.
