# ADR-0023: In the browser, physics runs in a Web Worker and three.js draws on the page

| | |
|---|---|
| Status | Accepted |
| Date | 2026-12-16 |
| Sprint | 3 |
| Story / design | FP-32, FP-34, [DD-002](../design/DD-002-3d-in-the-browser.md) |

**Context.**
- Python in the browser (Pyodide) runs on whichever thread loads it. A physics step plus Python overhead takes
  milliseconds, and blocking the page makes input and drawing stutter.
- funground-web already runs sketches in a Web Worker.
- three.js is the most widely used WebGL library, and runs on phones.

**Decision.**
- **The worker:** Pyodide and the physics world run in a Web Worker.
- **The page:** a three.js viewer on the page draws from wire messages (ADR-0022).
- **The protocol:** pull. The page asks for one frame at a time (`tick` with the elapsed time), and the
  worker answers with that frame's messages. There is never more than one request in flight.

**Consequences.**
- **Responsiveness:** the page stays responsive.
- **Self-pacing:** a slow phone simply gets fewer physics frames per second. Frames never queue up behind
  each other.
- **Smoothing:** the drawing blends between the last two steps (ADR-0021) on the Python side, so even at a low
  tick rate motion stays steady.
- **Cost:** one message per frame, a few KB.

**Alternatives.**
- **Pyodide on the page:** stutters.
- **OffscreenCanvas in the worker:** uneven support on phones, and Python and drawing would compete.
- **Push (the worker sends frames as fast as it can):** frames queue up on a slow page.
