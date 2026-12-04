# Make a switch from two wires
import funground as f
import board


def setup():
    f.size(640, 400)
    board.connect("COM4")


def draw():
    board.listen()
    f.background("black")
    f.fill("gray")
    if board.wire:
        f.fill("limegreen")
    f.circle(320, 200, 200)


f.run()
