# 1. A first world

<img src="../images/01_falling_ball.png" width="320" align="right">

Run `examples/01_falling_ball.py`. A ball falls, bounces a few times, and settles. Click to drop more.

```python
import funground as f
from funground_physics import World

world = World(gravity=9.8)

def setup():
    f.size(500, 400)
    world.walls(f.width, f.height)
    world.ball(250, 60, 50, bounce=0.6)

def draw():
    f.background("ivory")
    world.update()
    world.draw()

f.run()
```

## What each line does

* **`World(gravity=9.8)`** makes an empty world. *Gravity* is the pull towards the floor; 9.8 metres per
  second per second is the Earth's (each second, a falling thing goes 9.8 m/s faster). Try 1.6, the Moon's.
* **`world.walls(width, height)`** adds four *fixed* bodies round the edge of the canvas. A fixed body never
  moves, whatever hits it: floors, walls, shelves.
* **`world.ball(x, y, diameter, bounce=0.6)`** adds a *body*: a thing that moves, turns and collides. It
  starts where you put it, still; gravity does the rest.
* **`world.update()`** moves the world on by the time since the last frame.
* **`world.draw()`** draws every body.

## Units: pixels on screen, metres inside

You place things in pixels, like any FunGround drawing. Inside, the engine works in metres, because real
physics (gravity 9.8, a ball 0.5 m wide) behaves best at real sizes. `scale` says how many pixels make one
metre: 50 unless you choose otherwise.

```
   screen (pixels)                      inside the engine (metres)
   (0,0) ─────────▶ x                    y ▲
     │    ● ball at (250, 60)              │    ● ball at (5.0, 6.8)
     │      50 px wide                     │      1.0 m wide
     ▼ y                                  (0,0) ─────────▶ x
```

So a 50-pixel ball is a 1-metre ball. Keep bodies between about 5 and 500 pixels (0.1 m to 10 m) and the
engine is happiest. Angles are in degrees, turning clockwise on screen, like `f.rotate`.

## Time: fixed steps

The engine moves the world on in small *fixed steps* of 1/60 s. `update()` counts the real time since the
last frame and takes as many steps as fit, keeping the rest for next time. So a slow computer and a fast
one see the same motion. Two settings change time itself:

```python
world.speed = 0.5        # slow motion
world.running = False    # paused (world.step() then moves on one step by hand)
```

Screens refresh at their own rate (60, 90, 120 times a second…), which does not line up with the 1/60 s
steps. So the world *draws* each body between its last two steps, by how far the clock is into the next one:
motion looks smooth on any screen, and the physics is untouched. `world.smooth = False` turns this off. To
draw something that must stay exactly on a body (a label, a flame), use
`x, y, angle = world.drawn_position(body)` rather than `body.x`, which is the newest step's value.

## Things to try

1. Change `bounce=0.6` to `1.0`, then `0`. What does each look like?
2. Set gravity sideways: `World(gravity=(3, 9.8))` - gravity can be a direction (sideways, down).
3. Add `world.box(250, 300, 200, 20, fixed=True, angle=15)`: a fixed, tilted shelf.

**In short:** a `World` holds bodies; `update()` moves it on in fixed 1/60 s steps; `draw()` draws it.
You work in pixels and degrees; the engine works in metres, with `scale` pixels to the metre.
