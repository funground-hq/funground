# ADR-0009: Bounce on MuJoCo's soft contacts

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D9 in the old `docs/developer/decisions.md` |

**Context.** MuJoCo has no restitution coefficient; a contact is a stiff spring with damping (`solref`).

**Decision.** For `bounce > 0`, set `solref = [-20000, -50·(−ln bounce)]` (negative values mean direct
stiffness and damping) and a hard `solimp = [0.99, 0.99, 0.001, 0.5, 2]`. Measured: rebound speed ≈
exp(−damping / 50), so `bounce` ≈ the fraction of speed returned, like Box2D's restitution.

**Consequences.** Approximate, measured empirically; it depends on the time step. Documented as "roughly".
