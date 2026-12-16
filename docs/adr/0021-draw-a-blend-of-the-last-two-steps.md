# ADR-0021: Draw a blend of the last two physics steps

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-16 |
| Sprint | 2 |
| Story / design | FP-23, [DD-001](../design/DD-001-smooth-drawing.md) |

**Context.** Fixed physics steps (ADR-0003) and a screen's refresh rate do not line up, so motion judders on
90/120/144 Hz screens and whenever the browser drops a frame.

**Decision.**
- **What is drawn:** each body is drawn at its pose blended between the last two steps, by how far the clock
  is into the next step (`alpha = waiting / step_size`).
- **Default:** on, as `world.smooth = True`.
- **What is not blended:** physics state and the body properties (`x`, `y`, `angle`, `position`) stay the true,
  newest values.

**Consequences.**
- Smooth motion on any refresh rate, with physics and determinism unchanged.
- The drawing is up to one step (16.7 ms) behind the physics.
- Bodies moved by code jump at once: blending is cleared on teleports.
- Extras drawn at `body.x` can be one step ahead of the body; `world.drawn_position(body)` fixes that.

**Alternatives.**
- **Extrapolate by velocity:** overshoots at every collision.
- **A variable time step:** breaks determinism.
- **Leave it:** judder.
