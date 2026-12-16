# ADR-0013: push, thrust, twist

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D13 in the old `docs/developer/decisions.md` |

**Decision.** `push(v)` changes velocity at once by v, whatever the mass (an impulse of mass × v): a jump.
`thrust(a)` accelerates by a during this frame's update only (a force of mass × a every step); call it every
frame it should act: an engine, wind. `twist` is thrust for rotation. Mass never matters to the learner's numbers,
so "jump 300 px/s" means the same for a pebble and a boulder.

**Consequences.** Pending thrust is cleared at the end of `update()`; it must wake the body (see notes). In 3D,
`twist` uses mass × 0.01 m² instead of the true inertia (a simplification).
