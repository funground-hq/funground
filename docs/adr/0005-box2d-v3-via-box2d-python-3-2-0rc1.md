# ADR-0005: Box2D v3 via box2d-python 3.2.0rc1

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D5 in the old `docs/developer/decisions.md` |

**Context.** Box2D v3 (2024) is a rewrite: faster, deterministic across platforms, with a different API from
v2 tutorials. The stable box2d-python 0.1.2 lacked Python 3.14 and several platforms.

**Decision.** Pin `box2d-python==3.2.0rc1` (a release candidate) on purpose; move to 3.2.0 when released. It is
one *abi3* wheel per platform (one build serves every Python ≥ 3.12) and uses cffi, which Pyodide ships.

**Consequences.** `requires-python >= 3.12` (funground itself allows 3.11). A prerelease pin must be revisited.

**Alternatives.** pybox2d (Box2D v2, unmaintained); our own binding (more work, no gain yet).
