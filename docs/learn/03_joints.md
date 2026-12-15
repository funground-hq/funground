# 3. Joints

<img src="../images/04_pendulums.png" width="420" align="right">

Examples: `04_pendulums.py`, `05_bridge.py`, `06_hill_car.py`.

A *joint* ties two bodies together (or a body to the world, when the second body is `None`). Each kind of
joint takes away some of the ways the bodies could move apart. That is all a machine is: bodies, and rules
about how they may move together.

```
 hinge        ●──o──●      pinned at one point: may only turn about it          (a door, an elbow, a wheel)
 rod          ●───────●    stays the same length; both ends may turn            (a stick, pinned at both ends)
 rope         ●┄┄┄┄┄┄┄●    no longer than its length; may go slack              (a string)
 spring       ●╱╲╱╲╱╲╱●    pulled back to its length, bouncing                  (suspension, a trampoline)
 slider       ●══▶ ●       may only slide along one line                        (a piston, a drawer)
 weld         ●■●          not allowed to move at all relative to each other   (glue)
 wheel        chassis ⊥ ●  a spinning wheel on a springy upright                (a car)
```

```python
world.hinge(a, b, x, y)                         # pin a to b at (x, y); b=None pins it to the world
world.rod(a, b, ax, ay, bx, by)                 # from the point (ax, ay) on a to (bx, by) on b
world.rope(a, b, ax, ay, bx, by, length=150)
world.spring(a, b, ax, ay, bx, by, stiffness=3, damping=0.2)
world.slider(a, b, x, y, direction=0, limits=(-50, 50))
world.weld(a, b, x, y)
world.wheel(chassis, wheel, motor_speed=0, strength=20, suspension=4)
```

A spring's `stiffness` is how many times a second it would bounce; `damping` from 0 (bounces for ever) to
1 (settles at once, without overshooting).

## Angles, limits and motors

A hinge's angle is 0 where the bodies were when you joined them, and grows as `a` turns clockwise.

* `limits=(-30, 60)` stops it turning further than those angles - a knee, a flipper.
* A *motor* turns it by itself: `motor_speed=180` aims for half a turn a second, using at most `strength`
  of turning force (newton-metres). A weak motor slows down under load; a strong one does not.
  Change it any time: `hinge.motor_speed = -180`.
* A hinge spring pulls it towards an angle: `spring=2, damping=0.5, target=45`.

Reading joints: `hinge.angle`, `hinge.speed`, and every joint's `force` - how hard it is being pulled,
in newtons. The bridge in example 05 breaks a joint when its force passes a limit:

```python
for joint in list(links):
    if joint.force > breaking_force:
        joint.remove()
```

## A car, step by step

```
         ┌────────┐
     ┌───┘ cabin  └───┐   chassis: a box, plus a box for the cabin (one body, two parts)
     └─┬───────────┬──┘
       ⊥ suspension ⊥     wheel joints: each holds a wheel on a spring, lets it spin,
      (●)         (●)     and its motor turns it (clockwise drives right)
 ~~~~~~~~~~~~~~~~~~~~~~~~ ground through many points
```

Example 06 drives both wheels with `motor_speed` while an arrow key is held, and follows the car with a
*camera*: `f.translate(f.width / 3 - car.x, ...)` before `world.draw()` slides the whole world so the car
stays put on screen.

## Things to try

1. Make a chain: ten small boxes, each hinged to the next, the first to the world. Drag the end.
2. In example 05, lower the breaking force slider and drop a heavy weight (`w`).
3. In example 06, give the car a third wheel, or `suspension=1` (very soft).

**In short:** joints tie bodies together - hinge, rod, rope, spring, slider, weld, wheel. Hinges and
wheels can have motors (a target speed and a strength) and limits; every joint reports its force.
