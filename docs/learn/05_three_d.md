# 5. Three dimensions

<p><img src="../images/10_first_3d_world.png" width="32%"> <img src="../images/11_printed_parts.png" width="32%">
<img src="../images/12_robot_arm.png" width="32%"></p>

Examples: `10_first_3d_world.py`, `11_printed_parts.py`, `12_robot_arm.py`. Needs
`pip install "funground-physics[three]"`.

The 3D world has the same shape as the 2D one - make bodies, `update()`, `draw()` - with a different
engine underneath (MuJoCo, built for robots) and three differences.

## 1. Metres, and z is up

Everything is in metres, kilograms and seconds. Positions are three numbers, `(x, y, z)`: x and y lie along
the floor, z points up.

```
          z (up)
          │
          │    ● ball at (1, 0.5, 2): 1 m along x, 0.5 m along y, 2 m up
          │
          └────────── x
         ╱
        y
```

## 2. Shapes

```python
from funground_physics.three import World
world = World(gravity=9.8)
world.ground(size=8, tiles=16)                              # a floor at z = 0
world.ball((0, 0, 2), 0.5)                                  # centre, diameter
world.box((1, 0, 1), (0.4, 0.4, 0.2), rotation=(0, 0, 30))  # centre, size along x/y/z, turned
world.capsule((0, 0, 1), (1, 0, 1), 0.2)                    # from one end's centre to the other's
world.cylinder((0, 0, 0), (0, 0, 0.3), 0.5)                 # likewise
world.mesh((0, 0, 1), solid)                                # any solid: see below
```

A `rotation` is three angles in degrees: about x, then about y, then about z. Materials are as in 2D:
`density` (1 is water, 1000 kg per cubic metre), `friction`, `bounce`; plus `fixed=True` or
`scripted=True` and a `color`.

## 3. A camera

You see a 3D world through `world.view`: it looks at `target` from `distance` metres away, `around`
degrees round and `above` degrees up. `world.look_with_mouse()` in `draw()` lets you drag to walk round and
zoom with the arrow keys; `world.view.follow = body` keeps a body in view.

The picture is drawn with ordinary FunGround shapes (each face of each solid is a filled polygon, nearest
drawn last, shaded by how directly it faces the light), so it works wherever FunGround does, with shadows
on the floor. `world.body_at(f.mouse_x, f.mouse_y)` tells what is under the mouse, and
`world.drag(f.mouse_x, f.mouse_y, f.is_mouse_pressed)` (called before `look_with_mouse`) lets you pick a
body up and throw it: it is pulled towards the point under the mouse, at the depth where you grabbed it.

## Printed parts: solids from Manifold

[Manifold](https://github.com/elalish/manifold) builds solids by adding and cutting simple ones -
*constructive solid geometry* (CSG) - and always gives a watertight solid a 3D printer can use:

```python
from manifold3d import Manifold
cup = Manifold.cylinder(0.5, 0.3, 0.34, 32) - Manifold.cylinder(0.5, 0.25, 0.29, 32).translate((0, 0, 0.06))
world.mesh((0, 0, 1), cup, color="tomato")
```

It is drawn exactly as built. How it **collides** is your choice:

```
   the solid             collide="hull" (default)        collide="pieces"
   │       │               ┌───────┐                       ┌┐     ┌┐
   │   ●   │               │   ●   │ ← the ball sits       ││  ●  ││ ← the ball falls in
   └───────┘               └───────┘   on an invisible lid └┴─────┴┘
```

- **`collide="hull"`**, the default: it collides as its *convex hull*, the shape cling film would make if
  stretched round it. That is fast and fine for nuts, gears and blocks, but a cup collides as if it were full.
- **`collide="pieces"`**: it is split into boxes that fill it, so a cup holds a ball:

  ```python
  world.mesh((0, 0, 0.3), cup, collide="pieces")
  ```

  The split lays a grid of small cubes (*voxels*, the 3D cousin of pixels) over the solid, keeps the cubes
  whose centres are inside, and merges them into at most 64 boxes. It takes a few milliseconds and gives the
  same result on every computer and in the browser. `detail=24` is how many cubes span the solid's longest
  side. Raise it if thin walls go missing; lower it for speed. A curved inside, like a bowl's, feels slightly
  stepped, one cube high.
- **`collide=[piece, piece, ...]`**: your own convex pieces, for example made with Manifold, or with
  `three.convex_pieces(cup, method="coacd")` when the CoACD library is installed. CoACD fits curved shapes
  closely but takes seconds and is not available in the browser, so make the pieces once, save them, and
  pass them in.

Example 11 drops balls into a cup with `collide="pieces"`.

![Example 11: a cup made with Manifold holds balls](../images/11_printed_parts.png)

## Joints and motors in 3D

A 3D hinge turns about an *axis* (a direction): `(0, 0, 1)` turns like a turntable, `(0, 1, 0)` lifts like
an elbow. Also `slider`, `ball_joint` (turns every way, like a shoulder) and `weld`.

```python
elbow = world.hinge(lower_arm, upper_arm, (0.5, 0, 0.45), (0, 1, 0),
                    motor="angle", strength=40, limits=(-150, 150))
elbow.target = 45          # degrees: drive there
```

| `motor=` | `target` means |
|---|---|
| `"speed"` | degrees a second to turn at |
| `"angle"` | the angle to drive to (and hold) |
| `"torque"` | the turning force to apply, in newton-metres |

`strength` is the most force the motor may use. `joint.angle`, `joint.speed` and `joint.force` read it.

## In the browser

The same 3D world runs in a web page: Python (Pyodide) steps it in the background, and three.js draws it with
the phone's or computer's graphics chip. A browser sketch is a file with `setup()` and, if you like,
`update(world, seconds)`:

```python
from funground_physics import three

def setup():
    world = three.World()
    world.ground()
    world.ball((0, 0, 2), 0.4, bounce=0.7)
    return world                       # the page draws it: no world.draw() here

def update(world, seconds):
    world.update(seconds)              # in the browser, update() is told how much time passed
```

Put it next to `web/demo.html` and open `demo.html?sketch=my_world.py` ([web/README.md](../../web/README.md)
says how to start the local server). Things to know:
- The first load takes about 4 seconds: Python itself is being downloaded and started.
- For phones, keep to about **20 moving bodies** for smooth motion.
- The mouse and keys do not reach the world yet.

![The browser demo: Python runs the physics, three.js draws it](../images/browser_demo.png)

## Things to try

1. In example 10, set `world.gravity = (0, 0, -1.6)` (the Moon) or `(2, 0, -9.8)` (a sideways wind).
2. In example 11, make your own part: a ring is a cylinder minus a thinner one.
3. In example 12, make the elbow motor `"speed"` and drive it with keys.

**In short:** metres, z up, positions as (x, y, z); balls, boxes, capsules, cylinders and any Manifold
solid (a dented one collides as it looks with `collide="pieces"`); a camera to look through; hinges about an
axis with speed, angle or torque motors; and the same world runs in a web page, drawn by three.js.
