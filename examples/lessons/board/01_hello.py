# Does the board answer?
import funground as f
import board


def setup():
    f.size(640, 200)
    board.connect("COM4")
    board.send("HELLO")


def draw():
    board.listen()
    f.background("white")
    f.fill("black")
    f.text_size(28)
    f.text("The board says: " + board.last, 30, 80)


f.run()
