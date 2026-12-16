# Backlog

Stories not yet planned into a sprint, roughly in order of value. Each one moves into a sprint page when planned.

| Story | What | Epic | Points |
|---|---|---|---|
| FP-50 | Run 3D sketches inside funground-web's real runner (with real FunGround and the Cairo wheels) | E4 | 5 |
| FP-51 | A desktop GPU renderer (pygfx or moderngl) for the 3D wire format | E5 | 5 |
| FP-52 | Agree the 3D IR with the Manifold integration session; one shared format | E2, E5 | 3 |
| FP-53 | Check determinism on Windows and macOS arm64 (CI matrix, after the move) | E7 | 2 |
| FP-54 | A neural-network learner example with Stable-Baselines3 on Reach3D | E3, E6 | 3 |
| FP-55 | FunGround: `delta_time` should follow the recording clock when headless (a FunGround change) | E7 | 2 |
| FP-56 | Evaluate Rapier as a second 3D engine (exact concave collisions, smaller download) | E2 | 5 |
| FP-57 | 2D soft bodies (rings of small bodies joined by springs) as a helper | E1 | 3 |
| FP-58 | Move to the new repository; switch CI on; copy sprint summaries to Lekhagar | E7 | 1 |
| FP-59 | Box2D: leave the release-candidate pin once box2d-python 3.2.0 is final | E1 | 1 |
| FP-60 | Report the 32-bit shift bug in `mju_writeNumBytes` to MuJoCo upstream | E4 | 1 |
| FP-61 | 3D: add and remove bodies without a full model rebuild (a pool of parked bodies, or MjSpec attach). A rebuild costs about 20 ms in the browser for 40 bodies (Sprint 3) | E2, E4 | 3 |
| FP-62 | Measure the browser demo on real phones (a mid-range Android, an iPhone); check the 4× estimate of FP-41 | E4 | 2 |
| FP-63 | Build the wire messages with numpy instead of per instance in Python: they cost 1–3 ms a frame in WebAssembly, a third of a phone's budget | E4, E5 | 2 |
