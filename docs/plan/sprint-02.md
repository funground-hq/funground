# Sprint 2: process in place; harden what exists

| | |
|---|---|
| Dates | 2026-12-16 |
| Goal | Work runs by the process (plan → design → ADR → build → verify), and the rough edges found in Sprint 1 are fixed |
| Capacity | 11 points |
| Status | **closed** |

## Stories

### FP-20: Process, plan and ADRs (points: 2)

**As** a maintainer, **I want** the plan, design docs and decisions in the repository, **so that** anyone
(person or agent) can pick up the work and see why it is the way it is.

**Acceptance criteria**
- [x] `docs/process/` describes the lifecycle, Definitions of Ready and Done, and has templates
- [x] `docs/plan/` has the epics, a page per sprint and a backlog
- [x] D1–D18 are ADR-0001–0018, one file each, with an index; `decisions.md` points to them

**Design:** none needed · **ADRs:** ADR-0019 · **Status:** done

**Done notes:** `docs/process/` (lifecycle, DoR/DoD, 4 templates); `docs/plan/` (epics, sprints 1–4, backlog);
`docs/adr/` has 0001–0018, one file each, plus an index. `decisions.md` links each D to its ADR. Commit `af69b16`.

### FP-21: A temporary home, and CI ready to switch on (points: 2)

**As** a maintainer, **I want** the work on a lasting branch, with CI written and runnable by hand,
**so that** nothing is lost when a container ends and CI starts the day the repository exists.

**Acceptance criteria**
- [x] branch `funground-physics` of funground-hq/funground holds the history; a local bare repository mirrors it
- [x] `ci/run_checks.sh` runs the tests, the examples and the docs link check, and exits non-zero on failure
- [x] `ci/github-actions.yml` runs the same checks on Linux, Windows and macOS (to activate after the move)

**Design:** none needed · **ADRs:** ADR-0020 · **Status:** done

**Done notes:** branch pushed and its tip checked against the local one; `/home/user/git/funground-physics.git`
mirrors it (it does not outlive the container). `ci/run_checks.sh` runs the tests and `tools/check_links.py`,
which found 3 links to design docs not yet written. `ci/github-actions.yml` covers 3 operating systems × 2
Python versions, and installs FunGround from `main` (PyPI has only 0.2). Commit `b753501`.

### FP-22: 3D `twist` uses the body's real inertia (points: 1)

**As** a learner, **I want** `body.twist(90)` to mean "speed up turning by 90°/s every second" for every
shape, **so that** the number means what the docs say.

**Acceptance criteria**
- [x] a box and a ball of different sizes, twisted the same in zero gravity, reach the same spin (±5 %)

**Design:** none needed · **ADRs:** — · **Status:** done

**Done notes:** `test_twist_means_the_same_turning_for_every_shape` checks a 0.2 m ball and a heavy box: both
reach 45°/s (±5 %). Writing it found a second bug: pending thrust and twist piled up across hand `step()`
calls (15.5× too much after 30 steps) in 2D and 3D. That is fixed too, with
`test_thrust_given_before_a_hand_step_acts_for_that_step_only`. Commit `add05ad`.

### FP-23: Smooth drawing between physics steps (points: 3)

**As** someone watching on a 90 or 120 Hz screen, **I want** motion drawn between fixed steps, **so that**
it does not judder when frames and steps do not line up.

**Acceptance criteria**
- [x] `world.smooth = True` (the default) draws each body at its pose blended between the last two steps,
      by how far the accumulator is into the next step
- [x] physics results are unchanged: `state_hash` is the same with and without smoothing
- [x] a test steps at 1/90 s frames and checks that drawn positions move evenly

**Design:** [DD-001](../design/DD-001-smooth-drawing.md) · **ADRs:** [ADR-0021](../adr/0021-draw-a-blend-of-the-last-two-steps.md) · **Status:** done

**Done notes:** in 2D and 3D. Tests: even motion at 1/90 s frames with `smooth` on and judder with it off;
`state_hash` the same either way; `move_to` drawn at once; the 3D frame's instance uses the blended pose.
`world.drawn_position(body)` was added for extras such as labels. Commit `85fe693`.

### FP-24: A reproducible MuJoCo build (points: 2)

**As** a maintainer, **I want** the MuJoCo wheel's inputs pinned and its size cut, **so that** the browser
build can be repeated and downloads less.

**Acceptance criteria**
- [x] `wasm/versions.env` pins the mujoco-core source archive's SHA-256; the build script checks it
- [x] the build script can strip the wheel of docs, tests and headers (`SLIM=1`), and the size is recorded

**Design:** none needed · **ADRs:** — · **Status:** done

**Done notes:** `MUJOCO_CORE_SHA256` is in `versions.env`, checked with `sha256sum -c`. `wasm/slim_wheel.py`
takes 3.67 MB down to 2.58 MB. `mujoco_smoke.mjs` on the slim wheel gives the same `qpos` and contact hash,
imports in 0.79 s and takes 0.088 ms per 20-body step. Commit `5e0816e`.

### FP-25: 3D learning environments can run in the browser with one thread (points: 1)

**As** a learner in the browser, **I want** `three` and `learn` to never ask MuJoCo for threads, **so that** the
same code runs in Pyodide (which has none).

**Acceptance criteria**
- [x] a test proves the adapter never calls MuJoCo's multithreaded APIs (`rollout`, `Batch`)
- [x] the developer docs state the rule

**Design:** none needed · **ADRs:** — · **Status:** done

**Done notes:** `test_nothing_asks_mujoco_for_threads` walks every module's syntax tree for `rollout`, `Batch`,
`nthread`, `threading`, `multiprocessing`; the rule is in implementation_notes.md. Commit `799adb5`.

## Risks

- Smoothing touches drawing in both 2D and 3D: risk of drawing bodies at stale poses after `move_to` or `reset`.
  Mitigation: reset the blend whenever a body is moved by code.

## Review

- 6 of 6 stories done, 11 points. Tests: 128 → 135, all passing.
- Found while testing FP-22: pending thrust piled up across hand steps, a real bug in 2D and 3D. It would have
  made any hand-stepped controller about 15× too strong.

- Checked at close with `ci/run_checks.sh --browser`: smoothing had made every step record all poses, including
  the hand steps of RL training. It now records only before the last step of each `update()`. Pyodide CEM
  training: 9.0 s → 7.4 s. In an `update()` loop it still costs about 0.1 ms a frame for 24 bodies in
  WebAssembly (0.158 ms a step there, against 0.047 ms without smoothing): small within a 16.7 ms frame. Commit
  "FP-23 follow-up".

## Retrospective

- **Keep:** writing the acceptance test first. It found the hand-step bug before the fix for the story itself.
- **Change:** design-doc links in later sprint pages broke the link check. Link a design doc only once it exists.
- **Try:** run `ci/run_checks.sh --browser` at every sprint close, not only the desktop checks.
