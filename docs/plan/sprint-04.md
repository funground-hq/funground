# Sprint 4: richer 3D, and a phone budget

| | |
|---|---|
| Dates | 2026-12-16 |
| Goal | Dented solids collide as they look, and we know how the browser demo fares on a phone-class CPU |
| Capacity | 9 points |
| Status | in progress |

## Stories

### FP-40: Concave solids collide as they look (points: 5)

**As** a maker of printed parts, **I want** a cup to hold a ball, **so that** dented solids behave as they look.

**Acceptance criteria**
- [x] `world.mesh(..., collide="pieces")` splits the solid into convex pieces and collides each one;
      the default `collide="hull"` is unchanged
- [x] a ball dropped into a cup stays inside it (test)
- [x] it works without extra packages; a better decomposition (CoACD) is available on request, never
      switched on just because it is installed (changed at design time: ADR-0025)
- [x] the learner's guide chapter 5 and example 11 show it

**Design:** [DD-003](../design/DD-003-dented-solids.md) · **ADRs:** [ADR-0025](../adr/0025-dented-solids-collide-as-boxes-from-voxels.md) · **Status:** done

**Done notes:** `three/_pieces.py` (`box_pieces`, `convex_pieces`), `Part.collide` and `Part.visible`, and
`world.mesh(collide=...)`. Tests in `tests/test_pieces.py` (10, written first). Measured:

| | built in (voxels) | CoACD |
|---|---|---|
| time to split a cup | 3–8 ms (14 ms in Pyodide) | 3.5–4.6 s |
| pieces for a round cup | 45 boxes at detail 24 | 18–33 hulls |
| the same on every platform | yes (checked in Pyodide) | no Pyodide build; depends on a seed |
| step time, cup and 9 balls | 0.26 ms (0.25 ms as a hull) | — |

A square cup splits into exactly 5 boxes: the floor and four walls. Example 11 now drops balls into its cup, and
chapter 5 explains the three ways to collide.


### FP-41: A phone budget for the browser demo (points: 2)

**As** a maintainer, **I want** the demo measured on a throttled, phone-sized Chromium, **so that** we know
how many bodies a phone can take.

**Acceptance criteria**
- [x] a script measures frames per second at 4× CPU throttling and a phone viewport, for 10, 30 and 60 bodies
- [x] the results and a recommended body budget are in `docs/developer/wasm.md`

**Design:** none needed · **ADRs:** — · **Status:** done

**Done notes:** `tools/phone_budget.mjs` and `web/budget_world.py`. The worker now reports its steps per tick and
the page its own time per frame, and the page's query string reaches the sketch as `options`. Found while
measuring: Chromium's CPU throttle does not slow Web Workers, and headless frame rates measure the software GPU,
not the phone. So the worker's phone cost is estimated (4×) and the real-phone check is backlog FP-62.
**Budget: up to 20 moving bodies at 60 fps on a mid-range phone, up to 40 at 30 fps.** Details are in
[wasm.md](../developer/wasm.md).


### FP-42: The learner's guide covers the browser (points: 2)

**As** a learner, **I want** to know how to run 3D sketches in the browser, **so that** I can share them.

**Acceptance criteria**
- [ ] a section in chapter 5 and a page in the developer docs describe the demo and its limits

**Design:** none needed · **ADRs:** — · **Status:** planned
