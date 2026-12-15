# 06 · A hill-climbing car: wheels, motors and a moving camera.
#
# A car is a body (the chassis) and two wheels joined to it by wheel joints. A wheel joint holds the wheel on a
# springy upright (the suspension), lets it spin, and can drive it with a motor: a target speed, and a strength
# (the most turning force the motor may use to reach it). Hills are ground: a fixed line through many points.
# Right/left arrows drive; up/down change the motor's strength. The view follows the car.

import math

import funground as f
from funground_physics import World

world = World(gravity=9.8)


def hill(x):
    """The height of the land at x: a few waves added together, growing as you go."""
    rise = min(1, x / 3000)
    return 330 - 60 * rise * math.sin(x / 260) - 35 * math.sin(x / 97 + 1) * rise - 15 * math.sin(x / 41)


def setup():
    global car, back, front, motor_strength
    f.size(720, 420)
    points = [(x, hill(x)) for x in range(-400, 8000, 20)]
    world.ground(points, friction=0.9)
    world.line(-400, 0, -400, 400)                                # a wall behind the start
    car = world.box(120, 250, 110, 26, density=1.5)
    car.fill = "crimson"
    car.add_box(-10, -22, 50, 20)                                 # a cabin on top (offsets from the centre)
    back = world.ball(80, 280, 38, friction=1.2)
    front = world.ball(160, 280, 38, friction=1.2)
    for w in (back, front):
        w.fill = "black"
        w.data = world.wheel(car, w, motor_speed=0, strength=40, suspension=4, damping=0.6)
    motor_strength = 40


def draw():
    global motor_strength
    f.background("lightskyblue")
    speed = 0
    if f.key_down("right"):
        speed = 900
    elif f.key_down("left"):
        speed = -900
    if f.key_down("up"):
        motor_strength = min(200, motor_strength + 1)
    if f.key_down("down"):
        motor_strength = max(5, motor_strength - 1)
    for w in (back, front):
        w.data.motor_speed = speed
        w.data.strength = motor_strength
    world.update()

    f.push()
    f.translate(f.width / 3 - car.x, f.height * 0.6 - car.y)     # the camera: move the world, not the car
    f.no_stroke()
    f.fill("olivedrab")
    left = int(car.x - f.width)
    f.begin_shape()
    f.vertex(left, 2000)
    for x in range(left, left + 2 * f.width, 20):
        f.vertex(x, hill(x))
    f.vertex(left + 2 * f.width, 2000)
    f.end_shape(close=True)
    world.draw()
    f.pop()

    f.fill("black")
    f.text_size(14)
    f.text(f"distance {car.x / world.scale:.0f} m   speed {car.speed / world.scale * 3.6:.0f} km/h   "
           f"motor strength {motor_strength} N·m (up/down)", 20, 30)


f.run()
