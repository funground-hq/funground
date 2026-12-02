# Left or right
import funground as f


def setup():
    f.size(640, 400)


def draw():
    f.background("white")
    if f.mouse_x < 320:
        f.fill("tomato")
    else:
        f.fill("royalblue")
    f.circle(f.mouse_x, f.mouse_y, 80)


f.run()
