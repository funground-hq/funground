# Follow the mouse
import funground as f


def setup():
    f.size(640, 400)


def draw():
    f.background("white")
    f.fill("tomato")
    if f.is_mouse_pressed:
        f.fill("seagreen")
    f.circle(f.mouse_x, f.mouse_y, 60)


f.run()
