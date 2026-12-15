# 01 · A falling ball: the smallest physics sketch.
#
# A world holds bodies. Each frame, world.update() moves the world on by the frame's time, and world.draw() draws
# every body. That is all a physics sketch needs. Click to drop another ball.

import funground as f
from funground_physics import World

world = World(gravity=9.8)          # 9.8 metres per second squared: the Earth's pull


def setup():
    f.size(500, 400)
    world.walls(f.width, f.height)               # a floor, two sides and a lid, so nothing escapes
    world.ball(250, 60, 50, bounce=0.6)         # x, y, diameter: all in pixels


def draw():
    f.background("ivory")
    world.update()                              # move the world on by this frame's time
    world.draw()                                # draw every body (walls are grey, others tomato)


def mouse_pressed():                            # funground calls this once for each click
    world.ball(f.mouse_x, f.mouse_y, f.random(20, 60), bounce=0.6)


f.run()
