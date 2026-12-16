# 11 · Printed parts: solids from Manifold, falling for real.
#
# Manifold (the manifold3d library) builds solids the way a 3D printer needs them: watertight, made by adding
# and cutting simple shapes (constructive solid geometry, "CSG"). Here a cup is a cylinder minus a smaller one,
# a nut is a hexagonal prism minus a cylinder, and a gear is a disc plus teeth. world.mesh() makes a body
# from any such solid: it is drawn exactly as built.
#
# How it collides is your choice. By default a solid collides as its "convex hull" - the shape cling film would
# make stretched round it - which is fast, but a cup would collide as if it were full. The cup here uses
# collide="pieces": it is split into boxes that fill it (from a grid of small cubes, "voxels"), so it holds the
# balls dropped into it. Space drops another part; b drops a ball into the cup.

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
    world.view.target, world.view.distance, world.view.above = (0, 0, 0.3), 4.5, 48
    world.mesh((-1, 0, 0.3), cup(), collide="pieces", color=COLORS[0])    # upright, so it can catch balls
    for i, make in enumerate(MAKERS[1:], start=1):
        world.mesh((i - 1, 0, 0.6), make(), rotation=(f.random(-20, 20), f.random(-20, 20), 0),
                   color=COLORS[i])
    for k in range(3):
        drop_ball(1.2 + 0.3 * k)


def drop_ball(height=1.5):
    world.ball((-1 + f.random(-0.08, 0.08), f.random(-0.08, 0.08), height), 0.16, color="steelblue", bounce=0.3)


def draw():
    world.drag(f.mouse_x, f.mouse_y, f.is_mouse_pressed)   # pick bodies up...
    world.look_with_mouse()                                # ...or drag empty space to look round
    world.update()
    world.draw()
    f.fill("black")
    f.text_size(14)
    f.text("drag a part to lift it, or empty space to look round · space: another part · b: a ball", 16, 26)


def key_pressed():
    if f.key == "b":
        drop_ball()
    elif f.key == " ":
        i = int(f.random(0, 3))
        world.mesh((f.random(-1, 1), f.random(-1, 1), 2), MAKERS[i](),
                   rotation=(f.random(0, 90), f.random(0, 90), 0), color=COLORS[i],
                   collide="pieces" if MAKERS[i] is cup else "hull")


f.run()
