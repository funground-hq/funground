# Bouncing balls: drop balls into a box and change how bouncy, slippery and heavy they are.
#
# Click to drop a ball where the mouse is. Space pauses, the right arrow steps one frame
# while paused, and the buttons reset the balls or shake the box.

import funground as f
from funground_physics import World

world = World(gravity=9.8, scale=50)        # 50 pixels make one metre
f.random_seed(3)


def setup():
    global bounce, friction, gravity, speed, reset_button, shake_button
    f.size(600, 400)
    bounce = f.create_slider(0, 1, 0.7, label="bounce")
    friction = f.create_slider(0, 1, 0.3, label="friction")
    gravity = f.create_slider(0, 20, 9.8, label="gravity")
    speed = f.create_slider(0.1, 2, 1, label="speed")
    reset_button = f.create_button("reset")
    shake_button = f.create_button("shake")

    world.walls(f.width, f.height)
    world.box(300, 260, 220, 14, fixed=True, angle=-12)       # a tilted shelf
    for i in range(14):
        add_ball(f.random(60, 540), f.random(30, 150))


def add_ball(x, y):
    ball = world.ball(x, y, f.random(18, 44), bounce=bounce.value(), friction=friction.value())
    ball.fill = f.hsb(f.random(0, 360), 70, 95)
    return ball


def draw():
    f.background("ivory")

    # The sliders change the world as it runs.
    world.speed = speed.value()
    world.native.gravity = (0, -gravity.value())   # the escape hatch: Box2D's own world
    for body in world.bodies:
        if not body.fixed:
            for shape in body.native.shapes:
                shape.restitution = bounce.value()
                shape.friction = friction.value()

    if reset_button.clicked():
        world.reset()
    if shake_button.clicked():
        for body in world.bodies:
            if not body.fixed:
                body.push(f.random(-200, 200), f.random(-500, -200))

    world.update()

    # A ball that lands flashes white for a moment.
    for a, b in world.touches():
        for body in (a, b):
            if not body.fixed:
                body.data = f.frame_count
    world.draw()
    for body in world.bodies:
        if body.data is not None and f.frame_count - body.data < 6:
            f.no_fill()
            f.stroke("white")
            f.stroke_width(3)
            f.circle(body.x, body.y, body.size[0] - 4)

    f.fill("black")
    f.no_stroke()
    f.text(f"time {world.time:.1f} s   balls {len(world.bodies) - 5}" + ("   PAUSED" if not world.running else ""), 30, 30)


def mouse_pressed():
    add_ball(f.mouse_x, f.mouse_y)


def key_pressed():
    if f.key == " ":
        world.running = not world.running
    elif f.key == "right" and not world.running:
        world.step()


f.run()
