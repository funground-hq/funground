# 2. Materials and forces

<img src="../images/02_bounce_and_slide.png" width="400" align="right">

Examples: `02_bounce_and_slide.py`, `03_shapes_and_mouse.py`.

## Shapes

| Maker | Makes | Notes |
|---|---|---|
| `world.ball(x, y, diameter)` | a circle | rolls |
| `world.box(x, y, width, height, rounded=0)` | a rectangle | `rounded`: corner radius |
| `world.capsule(x, y, length, thickness)` | a rod with round ends | good for limbs and players |
| `world.polygon(x, y, points)` | any *convex* shape, up to 8 corners | points are offsets from (x, y) |
| `world.line(x1, y1, x2, y2)` | a fixed thin line | ramps, slingshot walls |
| `world.ground(points)` | fixed land through many points | hills, tracks; see chapter 4 |

*Convex* means no dents: a straight line between any two points inside stays inside. A triangle or a
hexagon is convex; a star or an L is not. To make a dented body, add several convex parts to one body:

```python
cart = world.box(300, 100, 120, 20)       # the body's first part
cart.add_box(-50, -20, 10, 30)            # more parts, at offsets from its centre
cart.add_ball(40, 15, 20)
```

All the makers take `angle=` (degrees, clockwise), and one of `fixed=True` (never moves) or
`scripted=True` (moves only as your code says; see chapter 4).

## Materials

Three numbers say what a body is made of:

| | 0 means | 1 means | Feels like |
|---|---|---|---|
| `bounce` | stops dead on a hit (clay) | keeps all its speed (a perfect super-ball) | how springy |
| `friction` | slides for ever (ice) | grips well (rubber) | how grippy |
| `density` | — | water (1 kg per square metre in 2D) | how heavy for its size |

When two bodies touch, the engine mixes their materials: the bouncier of the two, and a friction between
both. A body's *mass* (how hard it is to speed up) is its density times its area: `body.mass`, in kg.
Change a material later with `body.set_material(bounce=0.9)`.

## Making bodies move: four ways

```
 set velocity       body.velocity = (200, 0)    it moves at once at 200 px/s, whatever it weighs
 push (a kick)      body.push(0, -400)          adds 400 px/s upwards, at once: a jump, a hit
 thrust (an engine) body.thrust(0, -900)        speeds it up by 900 px/s every second, but only during
                                                this frame: call it every frame the engine is on
 gravity            world.gravity = 9.8         thrust that every body feels, always
```

Turning works the same way: `body.spin = 90` (degrees a second), `body.twist(400)` (turning faster, for
this frame). A body's own sense of direction: `body.direction(0)` is its "forward" as a (x, y) of length 1,
`body.direction(-90)` its "up", turning as it turns - so a rocket thrusts along `direction(-90)`.

Other settings: `body.gravity_scale = 0` (floats, like a balloon; -1 falls upwards), `body.drag = 1`
(air resistance: a feather), `body.spin_drag`, `body.keep_upright()` (never turns).

**Why does mass not matter for push and thrust?** They are written as changes of *speed*, not forces, so a
learner's numbers mean the same thing for a pebble and a boulder. A real force on a heavier body would do
less - and you get that when bodies collide: the engine works out the forces of every contact itself.

## Picking things up

`world.drag(f.mouse_x, f.mouse_y, f.is_mouse_pressed)` in `draw()` lets you grab a body and throw it: it
joins the body to the mouse by a stretchy, invisible spring. `world.explode(x, y, radius, strength)` pushes
everything nearby away. `world.body_at(x, y)` tells which body is under a point.

## Things to try

1. In example 02, give the ice block `bounce=1` and drop it from high up.
2. Make a balloon: `b = world.ball(...)`, `b.gravity_scale = -0.2`, `b.drag = 2`.
3. In example 03, press `e` repeatedly at one spot. Then set `world.gravity = 0` - space!

**In short:** shapes are balls, boxes, capsules, convex polygons, lines and ground; bodies can have many
parts. Materials are bounce, friction and density. Move bodies by setting velocity, pushing (once) or
thrusting (each frame); gravity is a thrust everyone feels.
