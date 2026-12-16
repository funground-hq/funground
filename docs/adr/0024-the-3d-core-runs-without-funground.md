# ADR-0024: The 3D core runs without FunGround installed

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-16 |
| Sprint | 3 |
| Story / design | FP-33, [DD-002](../design/DD-002-3d-in-the-browser.md) |

**Context.**
- `funground_physics.three` imported FunGround at the top. It uses it to parse colours, read `delta_time`,
  read input and draw with the projection renderer.
- In a browser worker, FunGround's real build (with Cairo) is not there yet (FP-50).
- Headless RL training does not need drawing either.

**Decision.**
- **Lazy import:** `three` imports FunGround only where it draws or reads input or the frame clock.
- **Colours:** parsed by FunGround when it is installed (unchanged behaviour). Without it, a built-in parser
  takes the same forms: CSS colour names, `#rgb`, `#rrggbb`, `#rrggbbaa`, tuples of 0–255, and objects with
  `r`, `g`, `b`, `a`.
- **The clock:** without FunGround, `update()` needs its `seconds` argument.

**Consequences.**
- The world, the physics and the wire format work in a bare Python with numpy and MuJoCo: a browser worker,
  a training server.
- A second colour parser: a test checks it agrees with FunGround's on every CSS name.
- The 2D package is unchanged: it already imports FunGround only to draw.

**Alternatives.**
- **A stand-in `funground` module in the browser:** it hides real dependencies, and every new FunGround call
  breaks it.
- **Require FunGround everywhere:** that blocks the browser demo on FP-50.
