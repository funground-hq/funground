# Sprint 5: lighter and faster in the browser

| | |
|---|---|
| Dates | (next session) |
| Goal | More bodies on a phone: cheaper frame messages, and adding a body without a rebuild |
| Capacity | 7 points |
| Status | in progress |

## Stories

### FP-63: Build the wire messages with numpy (points: 2)

**As** a learner on a phone, **I want** each frame to cost less to send, **so that** more bodies fit the budget.

**Acceptance criteria**
- [x] `to_wire` packs instances from MuJoCo's arrays in one numpy operation, not one Python tuple per instance
- [x] the messages are unchanged (`tests/test_wire.py` passes as it is)
- [x] the time per frame in Pyodide is measured: target at most half of Sprint 4's (1.6 ms for 30 bodies)

**Design:** none needed (same format) · **ADRs:** — · **Status:** done

**Done notes:** `World._draw_arrays()` builds the frame as arrays, from a table of drawable geoms kept per built
model. `WireSender` uses it, and `frame()` is now made from it too, so the two cannot drift apart.
`test_the_fast_path_sends_the_same_messages` checks that the messages are byte-identical to `to_wire()` of the
IR for assorted worlds: no ground, joints shown, fixed, hidden and outlined bodies, no shadows, a background,
and blended poses. Measured in Pyodide (Chromium, `tools/phone_budget.mjs`), a frame's messages take:

| bodies | Sprint 4 | now |
|---|---|---|
| 10 | 0.95 ms | 0.74 ms |
| 30 | 1.6 ms | 0.72 ms (−55 %) |
| 60 | 2.2 ms | 0.85 ms |
| 90 | 3.0 ms | 0.88 ms |

The phone budget rises from about 20 to about 30 moving bodies at 60 fps (estimated). The guide and
[wasm.md](../developer/wasm.md) are updated.

### FP-61: Add and remove bodies without a full rebuild (points: 3)

**As** a game maker, **I want** to drop new shapes without a hitch, **so that** spawning feels smooth.

**Acceptance criteria**
- [ ] a design (DD-004) compares a pool of parked bodies with MjSpec's attach/detach, with measurements
- [ ] adding a body to a 40-body world costs under 5 ms in Pyodide (Sprint 3: about 20 ms)
- [ ] the `state_hash` checks still agree between native and Pyodide

**Design:** [DD-004](../design/DD-004-adding-bodies-without-a-rebuild.md) · **ADRs:** [ADR-0026](../adr/0026-add-and-remove-bodies-by-recompiling-the-kept-spec.md) · **Status:** planned

### FP-62: Measure on real phones (points: 2)

**As** a maintainer, **I want** the demo measured on real phones, **so that** the budget in the guide is true.

**Acceptance criteria**
- [ ] the demo's status line numbers from a mid-range Android phone and an iPhone are recorded in `wasm.md`
- [ ] the guide's budget is confirmed or corrected

**Design:** none needed · **ADRs:** — · **Status:** planned (needs a person with the phones)
