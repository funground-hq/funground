# Three ways to say a colour
import funground as f


def setup():
    f.size(640, 400)


def draw():
    f.background("white")
    f.no_stroke()
    f.fill("tomato")
    f.circle(220, 200, 220)
    f.fill(0, 120, 255)
    f.circle(420, 200, 220)
    f.fill(255, 200, 0, 140)
    f.circle(320, 200, 220)


f.run()
