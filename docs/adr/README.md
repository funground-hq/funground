# Architecture Decision Records

One decision per file. Each has a **status**:
- *Proposed*: under discussion.
- *Accepted*: in force.
- *Superseded by ADR-NNNN*: replaced, but kept so the history of a choice can be read.

Records are never deleted. New ones use the [template](../process/templates/adr.md) and take the next number.
All decisions are open for discussion: change one by writing a new ADR that supersedes it.

ADRs 1–18 were made in Sprint 1 and recorded after the fact. They were D1–D18 in the old single file.

| ADR | Decision | Status | Sprint |
|---|---|---|---|
| [ADR-0001](0001-2d-units-pixels-y-down-degrees-clockwise.md) | 2D units: pixels, y down, degrees clockwise | Accepted | 1 |
| [ADR-0002](0002-3d-units-metres-z-up-degrees.md) | 3D units: metres, z up, degrees | Accepted | 1 |
| [ADR-0003](0003-fixed-step-accumulator-at-most-8-steps-a-frame.md) | Fixed step, accumulator, at most 8 steps a frame | Accepted | 1 |
| [ADR-0004](0004-the-provider-boundary.md) | The provider boundary | Accepted | 1 |
| [ADR-0005](0005-box2d-v3-via-box2d-python-3-2-0rc1.md) | Box2D v3 via box2d-python 3.2.0rc1 | Accepted | 1 |
| [ADR-0006](0006-ground-chooses-the-chain-direction.md) | `ground()` chooses the chain direction | Accepted | 1 |
| [ADR-0007](0007-3d-an-engine-neutral-description-rebuilt-lazily.md) | 3D: an engine-neutral description, rebuilt lazily | Accepted; sped up by ADR-0026 | 1 |
| [ADR-0008](0008-the-3d-scene-ir.md) | The 3D scene IR | Accepted | 1 |
| [ADR-0009](0009-bounce-on-mujoco-s-soft-contacts.md) | Bounce on MuJoCo's soft contacts | Accepted | 1 |
| [ADR-0010](0010-motor-strength-the-force-torque-limit.md) | Motor strength = the force/torque limit | Accepted | 1 |
| [ADR-0011](0011-meshes-collide-as-their-convex-hull.md) | Meshes collide as their convex hull | Accepted; extended by ADR-0025 | 1 |
| [ADR-0012](0012-scripted-3d-bodies-are-mocap-bodies.md) | Scripted 3D bodies are mocap bodies | Accepted | 1 |
| [ADR-0013](0013-push-thrust-twist.md) | push, thrust, twist | Accepted | 1 |
| [ADR-0014](0014-no-numpy-in-the-2d-and-learning-core.md) | No numpy in the 2D and learning core | Accepted | 1 |
| [ADR-0015](0015-tiny-pure-python-learners.md) | Tiny pure-Python learners | Accepted | 1 |
| [ADR-0016](0016-gymnasium-shaped-not-gymnasium-dependent.md) | Gymnasium-shaped, not Gymnasium-dependent | Accepted | 1 |
| [ADR-0017](0017-determinism.md) | Determinism | Accepted; extended by ADR-0027 | 1 |
| [ADR-0018](0018-a-separate-distribution.md) | A separate distribution | Accepted | 1 |
| [ADR-0019](0019-process-in-the-repository.md) | Plans, designs and decisions live in the repository | Accepted | 2 |
| [ADR-0020](0020-temporary-home-on-a-branch.md) | A temporary home on a branch of funground-hq/funground | Accepted (temporary) | 2 |
| [ADR-0021](0021-draw-a-blend-of-the-last-two-steps.md) | Draw a blend of the last two physics steps | Accepted | 2 |
| [ADR-0022](0022-a-wire-format-for-the-3d-ir.md) | A versioned wire format for the 3D IR: JSON with base64 float32 arrays | Accepted | 3 |
| [ADR-0023](0023-physics-in-a-worker-three-js-on-the-page.md) | In the browser, physics runs in a Web Worker and three.js draws on the page | Accepted | 3 |
| [ADR-0024](0024-the-3d-core-runs-without-funground.md) | The physics and learning core runs without FunGround installed | Accepted | 3 |
| [ADR-0025](0025-dented-solids-collide-as-boxes-from-voxels.md) | Dented solids collide as boxes made from voxels; better tools are opt-in | Accepted | 4 |
| [ADR-0026](0026-add-and-remove-bodies-by-recompiling-the-kept-spec.md) | Add and remove free bodies by recompiling the kept MjSpec | Accepted | 5 |
| [ADR-0027](0027-numbers-for-the-engines-come-from-exact-arithmetic.md) | Numbers we give the engines come from exact arithmetic, not the platform's maths library | Accepted | 5 |

**In short:** one decision per file, numbered, with a status. Change a decision by superseding it, never by
deleting it.
