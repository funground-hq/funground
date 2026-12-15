# 03 · Shapes, and picking them up.
#
# Balls, boxes, rounded boxes, capsules and any convex polygon (up to 8 corners, no dents). Grab a body with the
# mouse and throw it: world.drag() pulls it towards the mouse with a stretchy invisible spring.
# Keys: b ball, x box, c capsule, t triangle, h hexagon - each drops at the mouse. e makes an explosion.

import math

import funground as f
from funground_physics import World

world = World(gravity=9.8)


def setup():
    f.size(640, 420)
    world.walls(f.width, f.height)
    world.box(320, 300, 300, 12, fixed=True, angle=8)
    for i in range(6):
        add("bxcth"[i % 5], 120 + i * 80, 80)


def add(kind, x, y):
    if kind == "b":
        body = world.ball(x, y, f.random(24, 50))
    elif kind == "x":
        body = world.box(x, y, f.random(30, 70), f.random(20, 50), rounded=f.random(0, 8))
    elif kind == "c":
        body = world.capsule(x, y, 70, 24, angle=f.random(0, 180))
    elif kind == "t":
        body = world.polygon(x, y, [(0, -26), (24, 16), (-24, 16)])
    else:
        body = world.polygon(x, y, [(28 * math.cos(a * math.pi / 3), 28 * math.sin(a * math.pi / 3))
                                    for a in range(6)])
    body.fill = f.hsb(f.random(0, 360), 55, 95)
    body.stroke = "black"


def draw():
    f.background("ivory")
    held = world.drag(f.mouse_x, f.mouse_y, f.is_mouse_pressed)
    world.update()
    world.draw()
    if held is not None:
        f.stroke("black")
        f.line(held.x, held.y, f.mouse_x, f.mouse_y)
    f.fill("black")
    f.no_stroke()
    f.text_size(14)
    f.text("drag to throw · b x c t h add shapes · e explodes", 24, 40)


def key_pressed():
    if f.key in ("b", "x", "c", "t", "h"):
        add(f.key, f.mouse_x, f.mouse_y)
    elif f.key == "e":
        world.explode(f.mouse_x, f.mouse_y, 200, strength=2)


f.run()
