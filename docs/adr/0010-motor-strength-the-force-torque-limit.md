# ADR-0010: Motor strength = the force/torque limit

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D10 in the old `docs/developer/decisions.md` |

**Context.** Box2D motors have a target speed and a *maximum torque*. MuJoCo actuators have gains.

**Decision.** In both dimensions `strength` is the most torque (N·m) or force (N) the motor may use. In 3D the
servos are stiff (`kv` or `kp` = strength × 20, critically damped for angle motors) and `forcerange` is
±strength, so the limit is what the learner feels.

**Consequences.** "Weak motor" means the same in 2D and 3D. An early version used strength as a gain, and a
"strong" motor barely moved: changed.
