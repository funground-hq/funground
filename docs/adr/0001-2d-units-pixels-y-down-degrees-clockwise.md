# ADR-0001: 2D units: pixels, y down, degrees clockwise

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D1 in the old `docs/developer/decisions.md` |

**Context.** Box2D works in metres, kilograms, radians, y up, and is tuned for objects from about 0.1 m to
10 m. A funground sketch works in pixels, y down, and `f.rotate` takes degrees clockwise on screen.

**Decision.** The learner speaks funground. `World(scale=50)` means 50 pixels make one metre, so a 30 px ball is
0.6 m (in Box2D's sweet spot). Gravity stays in m/s² (9.8 is Earth) because that number means something real.
Speeds are pixels a second, angles degrees clockwise, spin degrees a second clockwise.

**Consequences.** Every conversion lives in `_world2d.py` / `_body2d.py` / `_joints2d.py` (`_point_m`,
`_point_px`, sign flips). Two sign flips stack in places (y and angle), which is a source of bugs: see the hinge
notes in implementation_notes.md. Masses are in kg (area in m² × density), so a learner meets metres there.

**Alternatives.** Expose metres (honest, but every sketch needs conversions); scale = 1 (pixels as metres, which
puts ordinary objects at 30–600 "metres", where Box2D behaves badly).
