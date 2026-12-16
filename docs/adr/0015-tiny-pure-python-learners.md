# ADR-0015: Tiny pure-Python learners

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D15 in the old `docs/developer/decisions.md` |

**Context.** The goal is a learner *watching* a machine learn, in the browser too, and being able to read how.

**Decision.** `LinearPolicy` (weights · observation + bias, discrete = argmax, continuous = squashed) trained by
black-box search (random search, hill climbing, the cross-entropy method with decaying extra noise), plus
tabular Q-learning. Each is a few dozen lines.

**Consequences.** Good on Balance, Drone, Reacher, Crawler; weak on harder tasks (Reach3D) where a real library
via `as_gymnasium()` is the answer. Observations are designed so a linear policy can work (e.g. Reach3D gives
"turn / reach / climb to target" rather than raw x, y, z).
