"""The browser demo's world (FP-34): shapes rain onto a floor, and the camera turns slowly around them.

The worker runs it like a sketch: setup() once, then update(world, seconds) for each tick from the page.
It is plain funground_physics.three, the same code that runs on the desktop.
"""
import random

from funground_physics import three

COLORS = ["tomato", "steelblue", "goldenrod", "mediumseagreen", "orchid", "darkorange"]
MOST = 40
rng = random.Random(7)
since_drop = 0.0


def drop(world):
    x, y, z = rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), rng.uniform(2.5, 4.0)
    color = rng.choice(COLORS)
    kind = rng.randrange(3)
    if kind == 0:
        body = world.ball((x, y, z), rng.uniform(0.3, 0.6), color=color, bounce=0.4)
    elif kind == 1:
        body = world.box((x, y, z), (rng.uniform(0.25, 0.6), rng.uniform(0.25, 0.6), rng.uniform(0.25, 0.6)),
                         rotation=(rng.uniform(0, 90), rng.uniform(0, 90), 0), color=color)
    else:
        body = world.capsule((x - 0.25, y, z), (x + 0.25, y, z), rng.uniform(0.2, 0.35), color=color)
    body.spin = (rng.uniform(-3, 3), rng.uniform(-3, 3), rng.uniform(-3, 3))
    return body


def setup():
    world = three.World()
    world.ground(size=10)
    world.view.look((0, -7, 4), (0, 0, 0.6))
    for _ in range(12):
        drop(world)
    return world


def update(world, seconds):
    global since_drop
    since_drop += seconds
    if since_drop > 0.4:
        since_drop = 0.0
        drop(world)
        if len(world.bodies) > MOST:
            world.bodies[0].remove()
    world.view.orbit(around=6 * seconds)
    world.update(seconds)
