# Three shapes
import funground as f


def setup():
    f.size(640, 400)


def draw():
    f.background("white")
    f.fill("skyblue")
    f.rect(40, 60, 160, 100)
    f.fill("tomato")
    f.circle(320, 110, 100)
    f.fill("gold")
    f.ellipse(520, 110, 160, 80)


f.run()
