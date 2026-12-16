# Sprint 5: lighter and faster in the browser

| | |
|---|---|
| Dates | (next session) |
| Goal | More bodies on a phone: cheaper frame messages, and adding a body without a rebuild |
| Capacity | 7 points |
| Status | planned |

## Stories

### FP-63: Build the wire messages with numpy (points: 2)

**As** a learner on a phone, **I want** each frame to cost less to send, **so that** more bodies fit the budget.

**Acceptance criteria**
- [ ] `to_wire` packs instances from MuJoCo's arrays in one numpy operation, not one Python tuple per instance
- [ ] the messages are unchanged (`tests/test_wire.py` passes as it is)
- [ ] the time per frame in Pyodide is measured: target at most half of Sprint 4's (1.6 ms for 30 bodies)

**Design:** none needed (same format) · **ADRs:** — · **Status:** planned

### FP-61: Add and remove bodies without a full rebuild (points: 3)

**As** a game maker, **I want** to drop new shapes without a hitch, **so that** spawning feels smooth.

**Acceptance criteria**
- [ ] a design (DD-004) compares a pool of parked bodies with MjSpec's attach/detach, with measurements
- [ ] adding a body to a 40-body world costs under 5 ms in Pyodide (Sprint 3: about 20 ms)
- [ ] the `state_hash` checks still agree between native and Pyodide

**Design:** DD-004 (written at the start of FP-61) · **ADRs:** one for the chosen way · **Status:** planned

### FP-62: Measure on real phones (points: 2)

**As** a maintainer, **I want** the demo measured on real phones, **so that** the budget in the guide is true.

**Acceptance criteria**
- [ ] the demo's status line numbers from a mid-range Android phone and an iPhone are recorded in `wasm.md`
- [ ] the guide's budget is confirmed or corrected

**Design:** none needed · **ADRs:** — · **Status:** planned (needs a person with the phones)
