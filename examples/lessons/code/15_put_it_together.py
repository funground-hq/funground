# A night sky
import funground as f


def moon(x, y):
    f.fill("lemonchiffon")
    f.circle(x, y, 80)


def setup():
    f.size(640, 400)


def draw():
    f.background("midnightblue")
    if f.is_mouse_pressed:
        f.background("skyblue")
    f.fill("white")
    for i in range(12):
        f.circle(30 + i * 52, 60, 6)
    moon(f.mouse_x, f.mouse_y)


f.run()
