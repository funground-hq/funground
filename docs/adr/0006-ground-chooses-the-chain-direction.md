# ADR-0006: `ground()` chooses the chain direction

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D6 in the old `docs/developer/decisions.md` |

**Context.** Box2D v3 chains are *one-sided*: they collide only from one side, decided by the order of the
points. A learner should not need to know which.

**Decision.** `world.ground(points)` reorders the points: an open line is solid seen from above (`flip=True`:
from below, a ceiling); a loop keeps bodies inside (`inside=False`: outside). In Box2D's y-up frame, an open chain
is solid from above when its points run right to left, and a loop holds bodies in when it is clockwise. Two
points become a plain segment; three get a midpoint (chains need four).

**Consequences.** Drawing order of points no longer matters. Very steep or overhanging open grounds may still
surprise (they are one-sided by nature).

**Alternatives.** Two-sided segments for every edge (bodies snag on the joins: the reason chains exist).
