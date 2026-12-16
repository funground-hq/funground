# Plan

The work is organised as **epics** (big goals) → **sprints** (one working session each, with one goal) →
**stories** (`FP-NN`, small and checkable). How this works: [docs/process](../process/README.md).

## Epics

| Epic | Goal | Status |
|---|---|---|
| **E1** 2D engine | Box2D physics in FunGround's terms: shapes, joints, games | done (Sprint 1) |
| **E2** 3D engine | MuJoCo physics with Manifold solids, drawn through a renderer-independent IR | done; dented solids (Sprint 4) |
| **E3** Learning | Gymnasium-shaped environments and small learners | done (Sprint 1) |
| **E4** Browser | both engines and the 3D view working in Pyodide and the browser, on phones too | 2D and 3D run in the browser (Sprint 3); phone budget estimated (Sprint 4); faster in Sprint 5 |
| **E5** Renderers | more renderers for the 3D IR: three.js, then a GPU desktop renderer | three.js done (Sprint 3) |
| **E6** Learning material | examples and the learner's guide | done (Sprint 1); grows with each feature |
| **E7** Engineering | process, CI, reproducible builds, quality | Sprint 2 |

## Sprints

| Sprint | Goal | Points | Status |
|---|---|---|---|
| [1](sprint-01.md) | Build 2D, 3D and learning; examples and docs | (not estimated) | closed |
| [2](sprint-02.md) | Process in place; harden what exists | 11 | closed |
| [3](sprint-03.md) | See the 3D world in the browser | 18 | closed |
| [4](sprint-04.md) | Richer 3D: dented solids, and a phone budget | 9 | closed |
| [5](sprint-05.md) | Lighter and faster in the browser | 7 (5 done) | closed |

The [backlog](backlog.md) holds stories not yet planned into a sprint.

```
 Sprint 1 ███████████████ 2D · 3D · learning · examples · docs · MuJoCo spike      closed
 Sprint 2 ████            process · CI · smooth drawing · inertia · pinned builds          closed
 Sprint 3 ██████          3D wire format · three.js viewer · 3D in Pyodide · browser demo  closed
 Sprint 4 ███             dented solids · phone budget · browser docs                     closed
 Sprint 5 ██▌             faster wire messages · no rebuilds on add/remove · exact maths   closed
```

**In short:** seven epics. Sprint 1 built most of the engine. Sprints 2–4 add process and hardening, then 3D
in the browser, then richer 3D.
