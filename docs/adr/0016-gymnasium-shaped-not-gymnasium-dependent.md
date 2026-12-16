# ADR-0016: Gymnasium-shaped, not Gymnasium-dependent

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D16 in the old `docs/developer/decisions.md` |

**Decision.** `reset(seed) → (obs, info)` and `step(a) → (obs, reward, terminated, truncated, info)`, with own
`Box`/`Discrete`; `as_gymnasium()` wraps lazily. Gymnasium's `check_env` passes in the tests.
