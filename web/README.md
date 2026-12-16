# web/: the browser side

Python runs the 3D world in a Web Worker; three.js draws it on the page. The design is
[DD-002](../docs/design/DD-002-3d-in-the-browser.md).

| File | What it is |
|---|---|
| `viewer.js` | `Viewer(canvas)`: `apply(message)` for each wire message, then `render()`. Knows nothing of physics |
| `worker.js` | loads Pyodide, numpy, the MuJoCo wheel and `funground_physics`; runs a sketch; answers each `tick` |
| `demo.html` | the page: the viewer, the worker and a status line |
| `demo_world.py` | the demo's world: shapes rain onto a floor (a sketch with `setup()` and `update(world, seconds)`) |
| `viewer_check.html`, `check/stream.json` | the viewer's check page and its recorded stream (`tools/record_stream.py`) |

## Run the demo

You need Node (for three.js), a Pyodide distribution and the MuJoCo Pyodide wheel
([docs/developer/wasm.md](../docs/developer/wasm.md) says how to build it).

```
cd web && npm ci && cd ..
python tools/serve_web.py --mount /pyodide/=PATH/TO/pyodide --mount /wheels/=PATH/TO/WHEEL/FOLDER
```

Then open http://127.0.0.1:8000/web/demo.html. To run your own world, put a sketch next to the demo and open
`demo.html?sketch=my_world.py`.

## Check it

```
node tools/check_viewer.mjs                                   # the viewer, from a recorded stream
PYODIDE_DIR=... MUJOCO_WHEEL=... node tools/check_demo.mjs    # the whole path, in headless Chromium
```
