# Click to switch on the board's light
import funground as f
import board

lit = False


def setup():
    f.size(640, 400)
    board.connect("COM4")


def draw():
    board.listen()
    f.background("gold" if lit else "black")


def mouse_pressed():
    global lit
    lit = not lit
    board.send("LED 1" if lit else "LED 0")


f.run()
