# 11 · Printed parts: solids from Manifold, falling for real.
#
# Manifold (the manifold3d library) builds solids the way a 3D printer needs them: watertight, made by adding
# and cutting simple shapes (constructive solid geometry, "CSG"). Here a cup is a cylinder minus a smaller one,
# a nut is a hexagonal prism minus a cylinder, and a gear is a disc plus teeth. world.mesh() makes a body
# from any such solid: it is drawn exactly as built. It collides as its "convex hull" - the shape cling film
# would make stretched round it - so the cup collides as if it were full. Space drops more.

import math

import funground as f
from manifold3d import CrossSection, Manifold
from funground_physics.three import World

world = World(gravity=9.8)


def cup():
    outside = Manifold.cylinder(0.5, 0.3, 0.34, 32)                    # height, bottom radius, top radius, sides
    inside = Manifold.cylinder(0.5, 0.25, 0.29, 32).translate((0, 0, 0.06))
    return outside - inside


def nut():
    hexagon = Manifold.cylinder(0.18, 0.3, 0.3, 6)                     # a cylinder with 6 sides is a hexagon
    return hexagon - Manifold.cylinder(0.3, 0.13, 0.13, 24).translate((0, 0, -0.05))


def gear(teeth=12):
    disc = CrossSection.circle(0.34, 48)
    tooth = CrossSection.square((0.12, 0.12), center=True).translate((0.37, 0))
    outline = disc
    for i in range(teeth):
        outline = outline + tooth.rotate(360 * i / teeth)
    hole = CrossSection.circle(0.08, 24)
    return (outline - hole).extrude(0.12)


MAKERS = (cup, nut, gear)
COLORS = ("tomato", "goldenrod", "mediumseagreen")


def setup():
    f.size(640, 480)
    world.ground(size=6, tiles=12)
    world.view.target, world.view.distance, world.view.above = (0, 0, 0.3), 4.5, 30
    for i, make in enumerate(MAKERS):
        world.mesh((i - 1, 0, 0.6), make(), rotation=(f.random(-20, 20), f.random(-20, 20), 0),
                   color=COLORS[i])


def draw():
    world.drag(f.mouse_x, f.mouse_y, f.is_mouse_pressed)   # pick bodies up...
    world.look_with_mouse()                                # ...or drag empty space to look round
    world.update()
    world.draw()
    f.fill("black")
    f.text_size(14)
    f.text("drag a part to lift it, or empty space to look round · space drops another", 16, 26)


def key_pressed():
    if f.key == " ":
        i = int(f.random(0, 3))
        world.mesh((f.random(-1, 1), f.random(-1, 1), 2), MAKERS[i](),
                   rotation=(f.random(0, 90), f.random(0, 90), 0), color=COLORS[i])


f.run()
