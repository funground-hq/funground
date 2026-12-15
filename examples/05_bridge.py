# 05 · A rope bridge: many joints make a structure.
#
# Twenty planks, each hinged to the next, hang between two cliffs. Every joint is soft in a small way, so the
# bridge sags under weight like a real one. Click to drop crates; press w to drop a heavy weight (density 8:
# eight times heavier for its size). Hinges can break: joint.force tells how hard each one is being pulled,
# and any joint pulled harder than the slider's "breaking force" is removed.

import funground as f
from funground_physics import World

world = World(gravity=9.8)
links = []


def setup():
    global breaking
    f.size(760, 420)
    breaking = f.create_slider(200, 3000, 1500, label="breaking force (N)")
    world.walls(f.width, f.height)
    world.box(60, 300, 120, 220, fixed=True)                  # the two cliffs
    world.box(700, 300, 120, 220, fixed=True)
    left, right, n = 120, 640, 20
    width = (right - left) / n
    previous = None
    for i in range(n):
        plank = world.box(left + width * (i + 0.5), 190, width - 2, 10, friction=0.9)
        plank.fill = "burlywood"
        links.append(world.hinge(plank, previous, left + width * i, 190))
        previous = plank
    links.append(world.hinge(previous, None, right, 190))
    for x in (250, 380, 500):
        drop_crate(x, 60)


def draw():
    f.background("lightcyan")
    world.update()
    for joint in list(links):
        if joint.force > breaking.value():
            joint.remove()
            links.remove(joint)
    world.draw(joints=False)
    f.fill("black")
    f.no_stroke()
    f.text_size(13)
    f.text(f"joints holding: {len(links)}    strongest pull now: {max((j.force for j in links), default=0):.0f} N",
           24, 40)


def drop_crate(x, y):
    crate = world.box(x, y, 40, 40, friction=0.8)
    crate.fill, crate.stroke = "peru", "saddlebrown"


def mouse_pressed():
    drop_crate(f.mouse_x, f.mouse_y)


def key_pressed():
    if f.key == "w":
        weight = world.ball(f.mouse_x, f.mouse_y, 46, density=8)
        weight.fill = "dimgray"


f.run()
