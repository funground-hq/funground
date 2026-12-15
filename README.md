# funground-physics

Physics for [FunGround](https://github.com/funground-hq/funground) sketches, in 2D and 3D. It is also a
place for games and for agents that learn. **A prototype**: it is not released yet, and names may change.

<p>
<img src="docs/images/04_pendulums.png" width="38%"> <img src="docs/images/08_pinball.gif" width="17%">
<img src="docs/images/11_printed_parts.png" width="21%"> <img src="docs/images/15_train_balance.png" width="21%">
</p>

| | Engine | What you get |
|---|---|---|
| **2D** `funground_physics` | [Box2D](https://box2d.org) v3 (via box2d-python) | balls, boxes, capsules, polygons and ground; 7 kinds of joint with motors and limits; sensors, rays, layers, events; mouse dragging; snapshots |
| **3D** `funground_physics.three` | [MuJoCo](https://mujoco.org) | balls, boxes, capsules, cylinders and any [Manifold](https://github.com/elalish/manifold) solid; hinges, sliders, ball joints with speed, angle or torque motors; a camera; a renderer that draws with FunGround shapes |
| **Learning** `funground_physics.learn` | either | environments shaped like [Gymnasium](https://gymnasium.farama.org)'s (five built in, and you can write your own); linear policies, the cross-entropy method, Q-learning; play any environment by keyboard |

```python
import funground as f
from funground_physics import World

world = World(gravity=9.8)                  # 50 pixels make one metre

def setup():
    f.size(600, 400)
    world.walls(f.width, f.height)
    world.ball(300, 80, 40, bounce=0.8)

def draw():
    f.background("ivory")
    world.update()                          # fixed steps of 1/60 s, whatever the frame rate
    world.draw()                            # ordinary FunGround drawing, so it works on desktop and in the browser

f.run()
```

```python
from funground_physics.learn import Balance, cross_entropy, evaluate

env = Balance()                             # keep a pole upright on a cart
policy = cross_entropy(env, generations=12) # about 3 seconds
print(evaluate(env, policy))                # 500.0: a perfect score
```

## Learn

* **[The learner's guide](docs/learn/README.md)**: six chapters, from a first world to learning agents.
* **[Examples](examples/)**: 19 runnable sketches, from simple to more involved. Each one has a picture in
  [docs/images](docs/images/).

| | |
|---|---|
| 01 – 03 basics | falling ball · bounce and slide · shapes and the mouse |
| 04 – 06 joints | pendulums and Newton's cradle · a breakable bridge · a hill-climbing car |
| 07 – 09 games | platformer · pinball · slingshot |
| 10 – 12 3D | first 3D world · 3D-printable parts from Manifold · robot arm |
| 13 – 19 learning | balance by hand · write a controller · train with CEM · Q-learning · your own environment · Gymnasium · reaching in 3D |

## Develop

* **[Developer docs](docs/developer/README.md)**: architecture, decision records, implementation notes,
  testing, the WebAssembly builds, and the roadmap.
* [docs/investigation.md](docs/investigation.md): the first investigation (integration points, versions,
  the browser, 3D options).

```sh
python -m pip install -e ".[dev]"           # Python 3.12 or newer
python -m pytest                            # 125 tests, about 20 s
python tools/record_example.py examples/08_pinball.py out.gif 4     # record without a window
```

| | |
|---|---|
| `funground_physics/_box2d.py` | the only module that imports `box2d` (the provider boundary) |
| `funground_physics/_world2d.py`, `_body2d.py`, `_joints2d.py`, `_draw2d.py` | the 2D world, in FunGround's units |
| `funground_physics/three/` | 3D: `_mujoco.py` (the only module that imports `mujoco`), the world, the scene description, the renderer |
| `funground_physics/learn/` | environments, spaces, learners, the player, the Gymnasium wrapper |
| `wasm/` | building the engines for the browser (Pyodide) |

In the browser, the 2D engine runs as a 424 KB WebAssembly wheel for Pyodide, and gives results identical
to the desktop. For 3D in the browser, see [docs/developer/wasm.md](docs/developer/wasm.md).

## Licence

LGPL-2.1-only, like FunGround. Box2D and box2d-python are MIT; MuJoCo is Apache-2.0.
