"""Touch a wire, or press a button, on an Arduino Uno and the window lights up.

The Uno runs line_link (the folder beside this file). When a wire joins pin 2 to GND, the Uno says "WIRE 1" by
itself; when the wire comes off, it says "WIRE 0". A push button between pin 2 and GND does the same. The sketch
reads those lines and counts the touches.

The same file runs in Play (Chrome or Edge on a computer: press Connect and choose the board) and on the desktop
(pip install pyserial, and set PORT). With no board, the mouse button stands in.
Guide: docs/guide/projects/12_talk_to_a_board.md.
"""
import funground as f
import serial

PORT = "COM4"              # desktop only: in Play you choose the board in the browser

link = None
heard = b""                # what the Uno has sent that is not yet a whole line
joined = False
touches = 0


def setup():
    global link
    f.size(480, 320)
    try:
        link = serial.Serial(PORT, 115200, timeout=0)
    except serial.SerialException:
        link = None


def listen():
    """Take every whole line the Uno has sent since the last frame."""
    global heard
    heard += link.read(link.in_waiting)
    *lines, heard = heard.split(b"\n")
    for line in lines:
        words = line.decode(errors="replace").split()
        if len(words) == 2 and words[0] == "WIRE":
            touch(words[1] == "1")


def touch(now):
    """Remember whether the wire is joined, and count each time it joins."""
    global joined, touches
    if now and not joined:
        touches += 1
    joined = now


def draw():
    if link:
        listen()
    else:
        touch(f.is_mouse_pressed)
    f.background("limegreen" if joined else "black")
    f.fill("black" if joined else "white")
    f.text_size(22)
    f.text_align("center", "center")
    f.text("JOINED" if joined else "open", f.width / 2, f.height / 2 - 20)
    f.text("touches: " + str(touches), f.width / 2, f.height / 2 + 20)
    if link is None:
        f.text("No board found: the mouse button is the wire", f.width / 2, f.height - 30)


f.run(fps=30)
