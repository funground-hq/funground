# 10 · A first 3D world.
#
# The 3D world works like the 2D one (make bodies, update, draw), with three differences:
#   * units are metres, and z points up (x and y lie along the floor)
#   * a position is three numbers (x, y, z); a box's size is three numbers too
#   * you see it through a camera, world.view: drag the mouse to walk round, up/down arrows zoom
# Drag a body to lift it and throw it. Press space to drop another shape, r to start again.

import funground as f
from funground_physics.three import World

world = World(gravity=9.8)


def setup():
    f.size(640, 480)
    world.ground(size=8, tiles=16)                                  # a chequered floor 8 m square
    world.view.target, world.view.distance = (0, 0, 0.5), 7        # look at this point, from 7 m away
    world.box((0, 0, 0.25), (2, 0.4, 0.5), fixed=True, color="slategray")    # a low wall
    for i in range(8):
        drop()


def drop():
    x, y, z = f.random(-1.5, 1.5), f.random(-1.5, 1.5), f.random(2, 4)
    kind = int(f.random(0, 4))                                      # 0, 1, 2 or 3
    color = f.hsb(f.random(0, 360), 60, 90)
    if kind == 0:
        world.ball((x, y, z), f.random(0.3, 0.6), color=color, bounce=0.5)
    elif kind == 1:
        world.box((x, y, z), (f.random(0.2, 0.6), f.random(0.2, 0.6), f.random(0.2, 0.6)),
                  rotation=(f.random(0, 90), f.random(0, 90), 0), color=color)
    elif kind == 2:
        world.capsule((x - 0.3, y, z), (x + 0.3, y, z + 0.2), 0.25, color=color)
    else:
        world.cylinder((x, y, z), (x, y, z + 0.3), 0.5, color=color)


def draw():
    world.drag(f.mouse_x, f.mouse_y, f.is_mouse_pressed)   # pick bodies up...
    world.look_with_mouse()                                # ...or drag empty space to look round
    world.update()
    world.draw()                       # clears the canvas to the sky colour, then draws the scene
    f.fill("black")
    f.text_size(14)
    f.text(f"{len(world.bodies)} bodies · drag one to lift it, or empty space to look round · space drops more", 16, 26)


def key_pressed():
    if f.key == " ":
        drop()
    elif f.key == "r":
        world.reset()


f.run()
