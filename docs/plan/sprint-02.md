# Sprint 2: process in place; harden what exists

| | |
|---|---|
| Dates | 2026-12-16 |
| Goal | Work runs by the process (plan → design → ADR → build → verify), and the rough edges found in Sprint 1 are fixed |
| Capacity | 11 points |
| Status | planned |

## Stories

### FP-20: Process, plan and ADRs (points: 2)

**As** a maintainer, **I want** the plan, design docs and decisions in the repository, **so that** anyone
(person or agent) can pick up the work and see why it is the way it is.

**Acceptance criteria**
- [ ] `docs/process/` describes the lifecycle, Definitions of Ready and Done, and has templates
- [ ] `docs/plan/` has the epics, a page per sprint and a backlog
- [ ] D1–D18 are ADR-0001–0018, one file each, with an index; `decisions.md` points to them

**Design:** none needed · **ADRs:** ADR-0019 · **Status:** planned

### FP-21: A temporary home, and CI ready to switch on (points: 2)

**As** a maintainer, **I want** the work on a lasting branch, with CI written and runnable by hand,
**so that** nothing is lost when a container ends and CI starts the day the repository exists.

**Acceptance criteria**
- [ ] branch `funground-physics` of funground-hq/funground holds the history; a local bare repository mirrors it
- [ ] `ci/run_checks.sh` runs the tests, the examples and the docs link check, and exits non-zero on failure
- [ ] `ci/github-actions.yml` runs the same checks on Linux, Windows and macOS (to activate after the move)

**Design:** none needed · **ADRs:** ADR-0020 · **Status:** planned

### FP-22: 3D `twist` uses the body's real inertia (points: 1)

**As** a learner, **I want** `body.twist(90)` to mean "speed up turning by 90°/s every second" for every
shape, **so that** the number means what the docs say.

**Acceptance criteria**
- [ ] a box and a ball of different sizes, twisted the same in zero gravity, reach the same spin (±5 %)

**Design:** none needed · **ADRs:** — · **Status:** planned

### FP-23: Smooth drawing between physics steps (points: 3)

**As** someone watching on a 90 or 120 Hz screen, **I want** motion drawn between fixed steps, **so that**
it does not judder when frames and steps do not line up.

**Acceptance criteria**
- [ ] `world.smooth = True` (the default) draws each body at its pose blended between the last two steps,
      by how far the accumulator is into the next step
- [ ] physics results are unchanged: `state_hash` is the same with and without smoothing
- [ ] a test steps at 1/90 s frames and checks that drawn positions move evenly

**Design:** [DD-001](../design/DD-001-smooth-drawing.md) · **ADRs:** ADR-0021 · **Status:** planned

### FP-24: A reproducible MuJoCo build (points: 2)

**As** a maintainer, **I want** the MuJoCo wheel's inputs pinned and its size cut, **so that** the browser
build can be repeated and downloads less.

**Acceptance criteria**
- [ ] `wasm/versions.env` pins the mujoco-core source archive's SHA-256; the build script checks it
- [ ] the build script can strip the wheel of docs, tests and headers (`SLIM=1`), and the size is recorded

**Design:** none needed · **ADRs:** — · **Status:** planned

### FP-25: 3D learning environments can run in the browser with one thread (points: 1)

**As** a learner in the browser, **I want** `three` and `learn` to never ask MuJoCo for threads, **so that** the
same code runs in Pyodide (which has none).

**Acceptance criteria**
- [ ] a test proves the adapter never calls MuJoCo's multithreaded APIs (`rollout`, `Batch`)
- [ ] the developer docs state the rule

**Design:** none needed · **ADRs:** — · **Status:** planned

## Risks

- Smoothing touches drawing in both 2D and 3D: risk of drawing bodies at stale poses after `move_to` or `reset`.
  Mitigation: reset the blend whenever a body is moved by code.
