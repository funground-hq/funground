# A sketch that keeps drawing
import funground as f


def setup():
    f.size(640, 400)


def draw():
    f.background("navy")
    f.fill("gold")
    f.circle(f.mouse_x, f.mouse_y, 60)


f.run()
