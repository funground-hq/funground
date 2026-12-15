# 08 · Pinball: motors, bouncy bumpers and scoring.
#
#   * flippers are boxes on hinges with motors: the hinge's limits stop them, the motor swings them up fast
#     while a key is held and drops them back when it is let go
#   * bumpers have bounce above 1, so they hit the ball away faster than it arrived (no real material does)
#   * the ball is a "bullet": checked carefully every step so it never passes through a thin flipper
#   * on_touch is called as two bodies begin to touch: here it scores the bumpers
#   * the table is one ground loop that keeps the ball inside it; gravity is weak, as a table only slopes a little
# Left/right arrows (or z and /) work the flippers. Space launches a new ball.

import math

import funground as f
from funground_physics import World

world = World(gravity=6)
score = 0
lit = {}


def setup():
    global left_hinge, right_hinge, bumpers
    f.size(420, 620)
    world.ground([(20, 20), (400, 20), (400, 470), (270, 560), (270, 620), (150, 620), (150, 560), (20, 470)],
                 loop=True, friction=0.2, bounce=0.3)
    bumpers = []
    for x, y, d in ((140, 160, 50), (280, 160, 50), (210, 250, 60), (110, 330, 34), (310, 330, 34)):
        bumper = world.ball(x, y, d, fixed=True, bounce=1.4)
        bumper.fill = "deepskyblue"
        bumpers.append(bumper)
    # Each flipper is a bar hinged at its outer end, resting tilted down towards the middle.
    length, tilt = 62, 25
    reach = (length / 2 * math.cos(math.radians(tilt)), length / 2 * math.sin(math.radians(tilt)))
    left = world.box(152 + reach[0], 554 + reach[1], length, 12, angle=tilt, friction=0.4)
    right = world.box(268 - reach[0], 554 + reach[1], length, 12, angle=-tilt, friction=0.4)
    left.fill = right.fill = "crimson"
    # Hinge angles count clockwise from where the body started: the left flipper rises anticlockwise (negative),
    # the right one clockwise (positive). The limits stop each between resting (0) and raised (50 degrees).
    left_hinge = world.hinge(left, None, 152, 554, limits=(-50, 0), motor_speed=600, strength=300)
    right_hinge = world.hinge(right, None, 268, 554, limits=(0, 50), motor_speed=-600, strength=300)
    world.on_touch = touched
    launch()


def launch():
    ball = world.ball(f.random(120, 300), 60, 20, bounce=0.4, friction=0.2, bullet=True)
    ball.fill = "silver"
    ball.stroke = "dimgray"
    ball.push(f.random(-150, 150), 0)


def touched(a, b):
    global score
    for bumper in (a, b):
        if bumper in bumpers:
            score += 10
            lit[bumper] = 8             # glow for 8 frames


def draw():
    f.background("midnightblue")
    up_left = f.key_down("left") or f.key_down("z")
    up_right = f.key_down("right") or f.key_down("/")
    left_hinge.motor_speed = -1200 if up_left else 600            # negative: anticlockwise, the flipper rises
    right_hinge.motor_speed = 1200 if up_right else -600
    world.update()
    for body in world.bodies:
        if body.y > 590:                                          # fell out between the flippers
            body.remove()
    for bumper in bumpers:
        bumper.fill = "white" if lit.get(bumper, 0) > 0 else "deepskyblue"
        lit[bumper] = lit.get(bumper, 0) - 1
    world.draw(joints=False)
    f.fill("white")
    f.text_size(18)
    f.text(f"score {score}", 30, 50)


def key_pressed():
    if f.key == " ":
        launch()


f.run()
