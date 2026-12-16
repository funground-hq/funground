# ADR-0014: No numpy in the 2D and learning core

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D14 in the old `docs/developer/decisions.md` |

**Context.** numpy exists in Pyodide, but it is a large download for a phone, and the 2D world has no use for it.

**Decision.** `funground_physics` (2D) and `learn` (spaces, environments, learners) are plain Python. numpy is
required only by `three` and by `as_gymnasium()`.
