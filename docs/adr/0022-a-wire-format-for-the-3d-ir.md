# ADR-0022: A versioned wire format for the 3D IR: JSON with base64 float32 arrays

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-16 |
| Sprint | 3 |
| Story / design | FP-30, FP-31, [DD-002](../design/DD-002-3d-in-the-browser.md) |

**Context.** The 3D IR (ADR-0008) exists as Python objects. A browser renderer, a desktop GPU renderer or a
file needs it as data. Frames go out 60 times a second; meshes are large but rarely change.

**Decision.**
- **Messages:** JSON messages, version 1. `mesh` messages are sent once per content key. `frame` messages
  carry the camera and the light, plus instances, segments and shadows as base64 little-endian float32
  arrays with a fixed stride.
- **Coordinates:** z up, metres, the world's own frame. Renderers convert.

**Consequences.**
- A 20-body frame is about 2.5 KB. The decoder is short in any language.
- float32 is only for drawing; physics stays float64.
- Not readable by eye: `from_wire` decodes it for debugging.
- Becomes the proposal for the shared 3D IR with the Manifold work (FP-52).

**Alternatives.**
- **Plain JSON numbers:** about 3× larger, and slower to parse.
- **glTF:** made for static assets, not pose streams.
- **Raw binary transfer:** smallest, but a second path; kept for later if needed.
