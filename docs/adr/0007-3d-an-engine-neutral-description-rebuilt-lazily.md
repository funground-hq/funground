# ADR-0007: 3D: an engine-neutral description, rebuilt lazily

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D7 in the old `docs/developer/decisions.md` |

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
