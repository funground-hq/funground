# ADR-0024: The physics and learning core runs without FunGround installed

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
- **Lazy import:** the whole package imports FunGround only where it draws, reads input or reads the frame
  clock. That covers the 2D world and its drawing module, the 3D world and its renderer, the learning
  environments' `draw_extras`, and the `Player`, `play` and `keyboard_action` exports, which load on first use.
- **Colours:** parsed by FunGround when it is installed (unchanged behaviour). Without it, a built-in parser
  uses FunGround's own table of 665 X11 names, copied by `tools/sync_colornames.py`, and the same forms:
  `#rrggbb`, `#rrggbbaa`, `0x…`, tuples of 0–255, and objects with `r`, `g`, `b`, `a`. Note that FunGround's
  names are X11's, not CSS's: `gray` is 190 and `green` is (0, 255, 0).
- **The clock:** without FunGround, `update()` needs its `seconds` argument.

Found while building: `import funground_physics.three` imported the parent package, and with it the 2D
drawing module. So the rule had to cover the whole package, not just `three`.
The same import also loaded Box2D (FP-33), so the package's top-level 2D names (`World`, `Body` and the joints)
now load on first use too: `from funground_physics import three` needs neither FunGround nor Box2D.
`test_3d_loads_without_box2d` checks it.

**Consequences.**
- 2D, 3D, learning and the wire format work in a bare Python: a browser worker, a training server.
  `test_physics_and_learning_run_without_funground` checks this with FunGround hidden.
- A second colour parser: `test_the_colour_fallback_matches_funground` checks every name and form.

**Alternatives.**
- **A stand-in `funground` module in the browser:** it hides real dependencies, and every new FunGround call
  breaks it.
- **Require FunGround everywhere:** that blocks the browser demo on FP-50.
