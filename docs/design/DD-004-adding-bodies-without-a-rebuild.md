# DD-004: Adding and removing bodies without a full rebuild

| | |
|---|---|
| Stories | FP-61 |
| Status | Accepted |
| ADRs | [ADR-0026](../adr/0026-add-and-remove-bodies-by-recompiling-the-kept-spec.md) |

## Problem

The 3D world is an engine-neutral description that is turned into a MuJoCo model when it changes (ADR-0007).
Every change rebuilds everything: Python makes a new MjSpec (MuJoCo's editable model description), MuJoCo
compiles it, and the state is copied across body by body. In the browser demo, a world of about 40 bodies
hitched for about 20 ms each time a shape was added. Games add and remove things all the time.

## Measurements first

`wasm/rebuild_bench.py` adds one ball to a resting heap of N bodies. Run natively, and in Pyodide by
`wasm/run_py.mjs`:

| N | full rebuild, as it was (native) | after fixing the copy (native / Pyodide) | of which MuJoCo's compile (native / Pyodide) | `MjSpec.recompile` (native / Pyodide) |
|---|---|---|---|---|
| 10 | 3.0 ms | 2.1 / 6.2 ms | 0.43 / 1.2 ms | 1.1 / 2.3 ms |
| 40 | 10.8 ms | 4.2 / 14.5 ms | 0.66 / 1.8 ms | 1.4 / 2.5 ms |
| 80 | 30.1 ms | 7.0 / 20.5 ms | 1.5 / 3.1 ms | 3.4 / 4.4 ms |

Two findings:
1. **A bug made it grow with the square of N.** The state was copied back with `set_body_pose` and
   `set_body_velocity`, and each of them ran `mj_forward`: a full recomputation of the whole model, twice per
   body. Fixed first: one `mj_forward` at the end.
2. **MuJoCo's compile is cheap; our Python is not.** Most of a rebuild is Python making the spec and copying
   the state. `MjSpec.recompile` keeps the spec, compiles the change and copies the state itself: 2.5 ms for 40
   bodies in Pyodide, against 14.5 ms.

## Options

| Option | For | Against |
|---|---|---|
| Only fix the copy | small change | 14.5 ms in Pyodide for 40 bodies: still a visible hitch on a phone |
| **Keep the spec; add and delete bodies in it; `recompile`** | MuJoCo's own route; 2.5 ms; the state is copied exactly | two paths to keep equal (tested); only for bodies with no joints |
| A pool of parked bodies (made in advance, switched on when needed) | no compile at all | a shape and size fixed per slot; parked bodies cost every step; a lot of bookkeeping |
| A second MuJoCo model per new body | none | contacts between models do not exist |

## Design

```
 _ensure()
   │ dirty?
   ├─ only free bodies added or removed (no joints, nothing else changed)   ──▶ incremental
   │     spec.worldbody.add_body(...)   (the same code as a full build)
   │     spec.delete(body spec)
   │     model, data = spec.recompile(model, data)      MuJoCo keeps qpos/qvel of what stays
   │     renumber: body ids, geom owners, mocap ids, the draw table
   └─ anything else (a joint, ground, a part on an existing body, gravity of a new kind…) ──▶ full rebuild
```

- **What counts as "anything else".** `World._changed(body)` marks a full rebuild unless the change is a new body
  getting its first parts. `ground()`, `hinge()` and the other joints, and removing a body that has joints, all
  mark one.
- **The same order as a full build.** A full build adds top-level bodies in the world's order; new bodies are
  last in that order, and the incremental path appends them last too. Deleting keeps the order of the rest.
  So both paths make the same model, apart from unused mesh assets left behind by a deleted body.
- **An exact copy in the full rebuild too.** The full rebuild now copies each free body's `qpos` and `qvel`
  slices as they are, instead of reading back a pose and velocity and setting them (which rounded the
  quaternion and the rotated velocity in their last bits). So the two paths give bit-identical states.
- **What MuJoCo carries over, and what we reset.** `recompile` copies the state. We set the time, the motors'
  controls and the scripted bodies' targets as the full build does, and clear the solver's warm start, as a
  fresh model has none. So the next steps are the same on both paths.
- `Built.spec` keeps the spec; `Built` also keeps a map from each body to its spec body, for deleting.

## Testing

| Criterion | Check |
|---|---|
| adding a body to 40 costs under 5 ms in Pyodide | `wasm/rebuild_bench.py` (natively and by `wasm/run_py.mjs`), recorded |
| both paths give the same world | `test_incremental_and_full_rebuilds_agree`: two worlds with the same adds and removes, one forced to rebuild fully; the same `state_hash` after every change and many steps |
| what is not incremental still works | the existing tests (joints, ground, parts) and `test_a_joint_forces_a_full_rebuild` |
| native and Pyodide agree | `wasm/three_scene.py` adds and removes bodies; its `state_hash` is compared by `three_smoke.mjs` |

## Risks and open questions

- `MjSpec.recompile` is younger than `compile`. If it misbehaves on a MuJoCo upgrade, a flag sends everything
  down the full path (`World._incremental = False`), and the equality test will catch a difference.
- Joined bodies still rebuild fully. Robots are built once, so this is acceptable for now.

## Changes while building

| Story | Change | Why |
|---|---|---|
| FP-61 | Names are read from the model's name table in one pass, not with `model.body(name)` each | in Pyodide the per-name accessor was most of what remained: 5.3 → 4.7 ms for 40 bodies |
| FP-61 | Scripted bodies' targets are carried across both kinds of rebuild | a full rebuild used to send a moved scripted body back to where it was made |
| FP-61 | Found a platform difference in `math.cos`, not in the incremental path; fixed by ADR-0027 | the new add-and-remove scene gave different hashes natively and in Pyodide; a box made at 63° started with a quaternion one bit apart |

## In short

Fix the copy that made rebuilds grow with the square of the bodies. Then, for the common game case (free bodies
appearing and disappearing), keep MuJoCo's spec and recompile just the change: 14.5 → about 2.5 ms for 40 bodies
in the browser. Both paths copy the state exactly, and a test holds them equal.
