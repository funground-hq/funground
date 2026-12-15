# funground-physics

Physics for [funground](https://github.com/funground-hq/funground) sketches. **A prototype**: not released, and its
names may change.

- **2D, with [Box2D](https://box2d.org)** (through [box2d-python](https://github.com/giorgosg/box2d-py) 3.2): balls,
  boxes, gravity, friction, bounce and collisions, drawn with ordinary funground calls.
- **3D**: being researched; see [docs/investigation.md](docs/investigation.md).

```python
import funground as f
from funground_physics import World

world = World()                     # gravity 9.8 downwards, 50 pixels to a metre

def setup():
    f.size(600, 400)
    world.walls(f.width, f.height)
    world.ball(300, 80, 40, bounce=0.8)

def draw():
    f.background("ivory")
    world.update()                  # fixed steps of 1/60 s, whatever the frame rate
    world.draw()                    # ordinary funground drawing

f.run()
```

You work in funground's units: pixels, degrees, y growing downwards, a body placed by its centre. Behind the scenes
Box2D works in metres, radians and y upwards; `scale` (pixels per metre) joins the two.

| | |
|---|---|
| `world.ball(x, y, diameter, bounce=, friction=, density=, fixed=)` | a ball |
| `world.box(x, y, width, height, angle=, ...)` | a box, by its centre |
| `world.walls(width, height)` | four fixed walls inside the canvas |
| `world.update()` / `world.step()` | move on by the frame's time / by one fixed step |
| `world.running`, `world.speed`, `world.reset()` | pause, slow motion, back to the start |
| `world.touches()` | pairs of bodies that began to touch in the last update |
| `world.body_at(x, y)` | the body under a point |
| `body.x`, `body.y`, `body.angle`, `body.velocity`, `body.push(x, y)`, `body.move_to(x, y)` | one body |
| `body.fill`, `body.look = function` | what is drawn, independent of the physics shape |
| `world.native`, `body.native` | Box2D's own objects, for everything else |

## Install (for now)

```sh
python -m pip install -e .          # Python 3.12 or newer: box2d-python 3.2 needs it
python examples/bouncing_balls.py
```

## Layout

| | |
|---|---|
| `funground_physics/_box2d.py` | the only module that imports `box2d` (the provider boundary, as in funground) |
| `funground_physics/_world2d.py` | the learner's world: funground units in, Box2D calls out, funground drawing |
| `examples/` | runnable sketches |
| `tests/` | `python -m pytest` |
| `tools/record_example.py` | records an example to a GIF without a window |
| `docs/investigation.md` | the technical investigation: integration points, versions, browser, 3D |

## Licence

LGPL-2.1-only, as funground. Box2D and box2d-python are MIT.
