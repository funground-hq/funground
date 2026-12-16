# Sprint 5: lighter and faster in the browser

| | |
|---|---|
| Dates | (next session) |
| Goal | More bodies on a phone: cheaper frame messages, and adding a body without a rebuild |
| Capacity | 7 points |
| Status | closed |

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
- [x] a design (DD-004) compares a pool of parked bodies with MjSpec's attach/detach, with measurements
- [x] adding a body to a 40-body world costs under 5 ms in Pyodide (Sprint 3: about 20 ms)
- [x] the `state_hash` checks still agree between native and Pyodide

**Design:** [DD-004](../design/DD-004-adding-bodies-without-a-rebuild.md) · **ADRs:** [ADR-0026](../adr/0026-add-and-remove-bodies-by-recompiling-the-kept-spec.md) · **Status:** done

**Done notes:** measured first (`wasm/rebuild_bench.py`, `wasm/run_py.mjs`). That found a bug: the state copy
ran `mj_forward` twice per body, so a rebuild grew with the square of the bodies. Then the design: DD-004 and
ADR-0026, keep the MjSpec and `recompile` when only free bodies come and go. Tests in
`tests/test_incremental.py` (5, written first) hold the two paths to the same `state_hash`, bit for bit.

| adding one body (Pyodide, Node) | Sprint 3 | copy fixed | now |
|---|---|---|---|
| 10 bodies | — | 6.2 ms | 2.8–3.6 ms |
| 40 bodies | ≈ 20 ms (demo) | 14.5 ms | **3.6–6.0 ms, median ≈ 4.2 ms** |
| 80 bodies | — | 20.5 ms | 5.4–5.9 ms |
| the demo's worst frame in a second | 23 ms | | 9.2 ms |

The target (under 5 ms for 40) was met in 3 of 4 runs. MuJoCo's recompile is 2.4 ms of it at best, and our code
about 1.6 ms. Found while checking native against Pyodide: `math.cos` differs in the last bit between the two
platforms' maths libraries. That is fixed by ADR-0027, and the three Pyodide scenes match bit for bit again.


### FP-62: Measure on real phones (points: 2)

**As** a maintainer, **I want** the demo measured on real phones, **so that** the budget in the guide is true.

**Acceptance criteria**
- [ ] the demo's status line numbers from a mid-range Android phone and an iPhone are recorded in `wasm.md`
- [ ] the guide's budget is confirmed or corrected

**Design:** none needed · **ADRs:** — · **Status:** carried over to the backlog: it needs a person with the phones

## Review

- 2 of 3 stories done, 5 of 7 points. FP-62 needs real phones and goes back to the backlog. Tests: 152 → 164,
  all passing.
- Frame messages are 55 % cheaper in the browser (FP-63), and adding a body costs about 4 ms instead of about
  20 ms (FP-61). The demo's worst frame fell from 23 ms to 9 ms. Phone budget, estimated: about 30 moving bodies
  at 60 fps.
- Found two bugs on the way:
  - a quadratic state copy on every rebuild
  - a last-bit difference in `math.cos` between platforms, which broke bit-identical results for some angles
    (ADR-0027)
- Checked at close with `ci/run_checks.sh --browser`: everything passed, and three scenes are bit-identical
  between native and Pyodide.

## Retrospective

- **Keep:** a new cross-platform check for each feature. The add-and-remove scene found the trigonometry
  difference that earlier scenes had passed by luck.
- **Change:** the first wins were bugs found by measuring, not design (the quadratic copy). Measure the
  current cost before writing a design doc that assumes where the cost is.
- **Try:** report ranges, not one number, for timings in Node and the browser. The same benchmark gave 3.6–6.0 ms.

