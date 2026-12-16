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
- [ ] `world.mesh(..., collide="pieces")` splits the solid into convex pieces and collides each one;
      the default `collide="hull"` is unchanged
- [ ] a ball dropped into a cup stays inside it (test)
- [ ] it works without extra packages; a better decomposition (CoACD) is available on request, never
      switched on just because it is installed (changed at design time: ADR-0025)
- [ ] the learner's guide chapter 5 and example 11 show it

**Design:** [DD-003](../design/DD-003-dented-solids.md) · **ADRs:** [ADR-0025](../adr/0025-dented-solids-collide-as-boxes-from-voxels.md) · **Status:** planned

### FP-41: A phone budget for the browser demo (points: 2)

**As** a maintainer, **I want** the demo measured on a throttled, phone-sized Chromium, **so that** we know
how many bodies a phone can take.

**Acceptance criteria**
- [ ] a script measures frames per second at 4× CPU throttling and a phone viewport, for 10, 30 and 60 bodies
- [ ] the results and a recommended body budget are in `docs/developer/wasm.md`

**Design:** none needed · **ADRs:** — · **Status:** planned

### FP-42: The learner's guide covers the browser (points: 2)

**As** a learner, **I want** to know how to run 3D sketches in the browser, **so that** I can share them.

**Acceptance criteria**
- [ ] a section in chapter 5 and a page in the developer docs describe the demo and its limits

**Design:** none needed · **ADRs:** — · **Status:** planned
