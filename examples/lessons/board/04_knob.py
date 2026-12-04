# Make a knob from a pencil line
import funground as f
import board


def setup():
    f.size(640, 480)
    board.connect("COM4")


def draw():
    board.listen()
    knob = board.read("A0")
    f.background("black")
    f.fill(f.hsb(knob / 4, 80, 95))
    f.circle(320, 240, 20 + knob / 3)
    f.fill("white")
    f.text_size(24)
    f.text("knob " + str(knob), 20, 20)


f.run()
