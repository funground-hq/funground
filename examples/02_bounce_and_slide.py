# 02 · Bounce and slide: what a body is made of.
#
# Every body has a material:
#   bounce   - how much speed it keeps after a hit (0: a lump of clay, 1: a perfect super-ball)
#   friction - how much it grips what it rubs against (0: ice, 1: rubber)
#   density  - how heavy each bit of it is (mass = density x area)
# On the left, five balls with bounce 0 to 1 fall side by side. On the right, three blocks slide down ramps of
# ice, wood and rubber. Press r to run it again; drag the sliders to change gravity and time.

import funground as f
from funground_physics import World

world = World(gravity=9.8)


def setup():
    global gravity, speed
    f.size(700, 420)
    gravity = f.create_slider(0, 20, 9.8, label="gravity")
    speed = f.create_slider(0.1, 2, 1, label="time speed")
    world.walls(f.width, f.height)
    for i, bounce in enumerate((0, 0.25, 0.5, 0.75, 1.0)):
        ball = world.ball(50 + i * 60, 60, 36, bounce=bounce)
        ball.fill = f.hsb(200 + i * 30, 60, 90)
        ball.name = f"bounce {bounce}"
    for i, (name, friction) in enumerate((("ice", 0.0), ("wood", 0.3), ("rubber", 1.0))):
        y = 140 + i * 95
        world.box(540, y, 260, 10, fixed=True, angle=20, friction=friction)    # the ramp, tilted 20 degrees
        block = world.box(440, y - 66, 34, 34, angle=20, friction=friction)   # resting on its high end
        block.fill = ("lightblue", "burlywood", "dimgray")[i]
        block.name = name


def draw():
    f.background("ivory")
    world.gravity = gravity.value()
    world.speed = speed.value()
    world.update()
    world.draw()
    f.fill("black")
    f.no_stroke()
    f.text_size(12)
    for body in world.bodies:
        if body.name:
            f.text(body.name, body.x - 22, body.y - 26)
    f.text(f"time {world.time:.1f} s", 24, 40)


def key_pressed():
    if f.key == "r":
        world.reset()            # every body back where it started


f.run()
