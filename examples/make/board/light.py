"""Click, and a light on an Arduino Uno turns on or off.

The Uno runs line_link (the folder beside this file). The sketch sends it a line of text, "LED 1" or "LED 0", and
the Uno switches its own small light, marked L on the board.

The same file runs in Play (Chrome or Edge on a computer: press Connect and choose the board) and on the desktop
(pip install pyserial, and set PORT). With no board, the window still changes, so you can try the sketch first.
Guide: docs/guide/projects/12_talk_to_a_board.md.
"""
import funground as f
import serial

PORT = "COM4"              # desktop only: in Play you choose the board in the browser

link = None
lit = False


def setup():
    global link
    f.size(480, 320)
    try:
        link = serial.Serial(PORT, 115200, timeout=0)
    except serial.SerialException:
        link = None


def draw():
    f.background("gold" if lit else "black")
    f.fill("black" if lit else "white")
    f.text_size(22)
    f.text_align("center", "center")
    f.text("The light is " + ("on" if lit else "off") + ". Click to change it.", f.width / 2, f.height / 2)
    if link is None:
        f.text("No board found", f.width / 2, f.height / 2 + 40)


def mouse_pressed():
    global lit
    lit = not lit
    if link:
        link.write(b"LED 1\n" if lit else b"LED 0\n")


f.run()
