# 12 · A robot arm: 3D joints and motors.
#
# A hinge in 3D turns about an axis (a direction): (0, 0, 1) turns like a lazy Susan, (0, 1, 0) lifts like an
# elbow. Each joint here has an "angle" motor: give it a target angle (joint.target, in degrees) and it drives
# there, using at most `strength` force. The arm stands on a fixed post; a box waits to be pushed off its stand.
# Keys: a/d turn the base, w/s lift the shoulder, q/e bend the elbow. Drag the box, or empty space to look round.

import funground as f
from funground_physics.three import World

world = World(gravity=9.8)
aims = {"base": 0.0, "shoulder": 0.0, "elbow": 0.0}


def setup():
    global joints
    f.size(640, 480)
    world.ground(size=6, tiles=12)
    world.view.target, world.view.distance, world.view.above = (0.3, 0, 0.5), 3.4, 28
    world.cylinder((0, 0, 0), (0, 0, 0.3), 0.36, fixed=True, color="dimgray")           # the post
    turret = world.cylinder((0, 0, 0.3), (0, 0, 0.4), 0.32, color="slategray")
    upper = world.capsule((0, 0, 0.45), (0.5, 0, 0.45), 0.14, color="steelblue")
    lower = world.capsule((0.5, 0, 0.45), (0.95, 0, 0.45), 0.12, color="lightsteelblue")
    joints = {
        "base": world.hinge(turret, None, (0, 0, 0.35), (0, 0, 1), motor="angle", strength=60),
        "shoulder": world.hinge(upper, turret, (0, 0, 0.45), (0, 1, 0), motor="angle", strength=80,
                                limits=(-100, 60)),
        "elbow": world.hinge(lower, upper, (0.5, 0, 0.45), (0, 1, 0), motor="angle", strength=40,
                             limits=(-150, 150)),
    }
    world.box((0.2, 0.9, 0.2), (0.3, 0.3, 0.4), fixed=True, color="burlywood")           # a stand
    world.box((0.2, 0.9, 0.55), (0.25, 0.25, 0.25), color="crimson", density=0.3)       # something to knock off


def draw():
    step = 1.5                                                     # degrees a frame while a key is held
    for name, minus, plus in (("base", "a", "d"), ("shoulder", "w", "s"), ("elbow", "q", "e")):
        aims[name] += step * (f.key_down(plus) - f.key_down(minus))
        joints[name].target = aims[name]
    world.drag(f.mouse_x, f.mouse_y, f.is_mouse_pressed)   # pick bodies up...
    world.look_with_mouse()                                # ...or drag empty space to look round
    world.update()
    world.draw()
    f.fill("black")
    f.text_size(13)
    f.text("a/d base · w/s shoulder · q/e elbow · drag to look round", 16, 24)
    f.text("   ".join(f"{n} {j.angle:5.0f}° (aim {aims[n]:.0f})" for n, j in joints.items()), 16, 44)


f.run()
