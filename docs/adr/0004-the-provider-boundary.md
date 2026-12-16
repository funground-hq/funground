# ADR-0004: The provider boundary

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D4 in the old `docs/developer/decisions.md` |

**Context.** funground's rule: one module imports each backend library.

**Decision.** `_box2d.py` is the only `import box2d`; `three/_mujoco.py` the only `import mujoco`. They expose
functions in the engine's units; the World never reads a native object's attributes itself. `world.native` and
`body.native` remain as an *escape hatch* (deliberate access to the engine for what the API lacks).

**Consequences.** Swapping an engine is one file. Tests grep the package to enforce it.

**Alternatives.** Subclassing the binding's classes: less code, but the binding's API would leak everywhere.
