# Bounce
import funground as f

x = 60
speed = 5


def setup():
    f.size(640, 400)


def draw():
    global x, speed
    f.background("navy")
    f.circle(x, 200, 60)
    x = x + speed
    if x > 610:
        speed = -5
    if x < 30:
        speed = 5


f.run()
