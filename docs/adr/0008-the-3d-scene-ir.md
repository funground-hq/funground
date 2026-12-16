# ADR-0008: The 3D scene IR

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 (recorded after the fact, in Sprint 1) |
| Sprint | 1 |
| Was | D8 in the old `docs/developer/decisions.md` |

**Context.** funground's 2D strength is a renderer-independent IR. 3D renderers vary more (numpy, three.js,
GPU on desktop), and meshes are too big to resend every frame.

**Decision.** `Scene.meshes` holds `Mesh`es keyed by a content hash (sha1 of float32 vertices + int32
triangles, 16 hex chars); `Frame.ops` holds small frozen dataclasses: `Camera`, `Light`, `Instance` (mesh key,
position, 3×3 row-major rotation, scale, colour, id, outline, layer), `Segment`, `Shadow`. Primitives are unit
meshes scaled per instance. The reference renderer draws into funground's 2D IR.

**Consequences.** Any renderer that can cache meshes by key can draw a frame cheaply; Manifold solids and
physics bodies end up in the same form. The IR is proposed to be shared with the Manifold session (not yet
agreed).

**Alternatives.** glTF scene per frame (too heavy); MuJoCo's own renderer (OpenGL, not in the browser via
Pyodide, and ties drawing to the engine).
