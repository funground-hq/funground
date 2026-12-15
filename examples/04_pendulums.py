# 04 · Pendulums: joining bodies together.
#
# A joint ties two bodies (or a body and the world) together, taking away some of their freedom to move:
#   hinge  - pinned at one point; they may only turn about it (a door, an elbow)
#   rod    - kept at the same distance, but free to turn (a stick with a pin at each end)
#   rope   - kept no further apart than its length, but may come closer (a string)
#   spring - pulled back towards its length, bouncing (a car's suspension)
# Left to right: a hinged pendulum, a double pendulum (it swings chaotically), a ball on a rope, a ball on a
# spring, and Newton's cradle. Drag anything with the mouse.

import math

import funground as f
from funground_physics import World

world = World(gravity=9.8)


def setup():
    f.size(860, 420)
    world.walls(f.width, f.height)
    world.box(430, 40, 800, 12, fixed=True)                       # the beam everything hangs from

    # A hinged stick: pinned to the world at its left end, starting level, so it swings down.
    stick = world.box(70 + 70, 60, 140, 12)
    world.hinge(stick, None, 70, 60)

    # A double pendulum: a second bar hinged to the far end of the first. Its swing is chaotic: a tiny change
    # at the start gives a completely different dance.
    a = world.box(220 + 50, 60, 100, 10)
    b = world.box(320 + 50, 60, 100, 10)
    world.hinge(a, None, 220, 60)
    world.hinge(b, a, 320, 60)
    a.fill, b.fill = "steelblue", "skyblue"

    # A ball on a rope and a ball on a spring.
    rope_ball = world.ball(380, 180, 40)
    world.rope(rope_ball, None, 380, 180, 380, 46, length=150)
    rope_ball.push(300, 0)
    spring_ball = world.ball(450, 200, 40)
    world.spring(spring_ball, None, 450, 200, 450, 46, stiffness=1.5, damping=0.05, length=120)
    spring_ball.fill = "goldenrod"

    # Newton's cradle: five balls on rods, just touching.
    for i in range(5):
        x = 640 + i * 40
        if i == 0:                                             # the first ball starts lifted out to one side
            ball = world.ball(x - 180 * math.sin(math.radians(50)), 46 + 180 * math.cos(math.radians(50)), 40,
                              bounce=1.0, friction=0)
        else:
            ball = world.ball(x, 226, 40, bounce=1.0, friction=0)
        ball.fill = "silver"
        world.rod(ball, None, ball.x, ball.y, x, 46)              # a stiff rod 180 px long up to the beam


def draw():
    f.background("ivory")
    world.drag(f.mouse_x, f.mouse_y, f.is_mouse_pressed)
    world.update()
    world.draw()


f.run()
