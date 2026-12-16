# ADR-0011: Meshes collide as their convex hull

| | |
|---|---|
| Status | Accepted; extended by [ADR-0025](0025-dented-solids-collide-as-boxes-from-voxels.md) (`collide="pieces"`) |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D11 in the old `docs/developer/decisions.md` |

**Context.** MuJoCo collides meshes as their convex hull (the shape cling film would make). A printed cup
collides as if full.

**Decision.** Accept it, document it ("split a dented shape into convex pieces"), draw the true mesh.

**Alternatives.** Convex decomposition (CoACD/V-HACD), MuJoCo SDF plugins, or Rapier (concave triangle
meshes): see the roadmap.
