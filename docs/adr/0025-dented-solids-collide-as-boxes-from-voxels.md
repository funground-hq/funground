# ADR-0025: Dented solids collide as boxes made from voxels; better tools are opt-in

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-16 |
| Sprint | 4 |
| Story / design | FP-40, [DD-003](../design/DD-003-dented-solids.md) |

**Context.**
- MuJoCo collides each mesh as its convex hull, so a cup collides as if it were full.
- The usual fix splits the solid into convex pieces ("convex decomposition"). The best tool, CoACD, took
  3.5–4.6 s for a 380-triangle cup on our machine. It has no Pyodide build, and its result depends on a
  random seed.
- The sprint plan said "a better decomposition is used when one is installed". If that were automatic, the
  same sketch would collide one way on a desktop with CoACD and another way in the browser without it. That
  would break the property ADR-0017 (determinism) and FP-33 protect: the same results everywhere.

**Decision.**
- `world.mesh(..., collide="hull")` stays the default (ADR-0011, which this extends).
- `collide="pieces"` uses the built-in split: cells of a voxel grid that are inside the solid, merged greedily
  into at most 64 axis-aligned boxes. numpy only, deterministic, milliseconds, cached per mesh.
- Better tools are **explicit**: `collide=[...]` takes the user's own convex pieces, and
  `three.convex_pieces(mesh, method="coacd")` makes them with CoACD when it is installed. Nothing changes
  behaviour because a package happens to be installed.
- The solid is drawn as it is; the pieces are hidden and carry the mass.

**Consequences.**
- A cup holds a ball on every platform, the same way.
- Curved and sloped inner surfaces are stepped by one voxel. `detail` trades accuracy for pieces.
- The plan's acceptance criterion is reworded from "used when installed" to "available on request".
- `Part` gains `collide` and `visible` flags, which are useful beyond this, for sensors and decorations.

**Alternatives.**
- **Use CoACD automatically when installed:** better shapes, but results differ by machine and world builds take
  seconds.
- **Split with Manifold planes:** this would make Manifold required for 3D, and choosing the planes is the hard part.
- **Ship CoACD for Pyodide:** a large native build for a feature that voxels cover; it can be revisited.
