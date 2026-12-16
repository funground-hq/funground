# ADR-0017: Determinism

| | |
|---|---|
| Status | Accepted; extended by [ADR-0027](0027-numbers-for-the-engines-come-from-exact-arithmetic.md) (exact arithmetic for what we give the engines) |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D17 in the old `docs/developer/decisions.md` |

**Decision.** Same scene + same steps ⇒ same result, checked by `world.state_hash()`. Box2D v3's hash matched
bit for bit between native Linux and WebAssembly. Environments reseed and rebuild on reset.

**Consequences.** Tests can compare runs and platforms. The 3D hash is a BLAKE2b digest of MuJoCo's
positions and velocities (not Python's `hash()`, which is salted per process), so it too compares across runs.
