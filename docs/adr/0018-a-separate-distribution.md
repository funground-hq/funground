# ADR-0018: A separate distribution

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D18 in the old `docs/developer/decisions.md` |

**Decision.** `funground-physics` is its own package (like `funground-ml`), LGPL-2.1-only like funground, with
extras `[three]` and `[learn]`. A stub in funground (`from funground import physics`) is a later, maintainer's
decision.
