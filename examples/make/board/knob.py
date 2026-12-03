"""Turn a knob on an Arduino Uno and watch a circle change.

The Uno runs line_link (the folder beside this file): it answers "READ A0" with a line like "A0 512"
(0 to 1023) and reports a button between pin 2 and GND by itself, as "WIRE 1" (pressed) or "WIRE 0".
The knob sets the circle's size and colour; while the button is held, the circle fills in.

With no board, the mouse stands in: left and right for the knob, a click for the button.
The same file runs in Play (Chrome or Edge on a computer: press Connect and choose the board)
and on the desktop (pip install pyserial, and set PORT).
Guide: docs/guide/projects/12_talk_to_a_board.md.
"""
import funground as f
import serial

PORT = "COM4"              # desktop only: in Play you choose the board in the browser

link = None
heard = b""                # what the Uno has sent that is not yet a whole line
started = 0
ready = False              # the Uno says READY when it starts
waiting = False            # a READ has gone and its answer has not come yet
asked_at = 0
knob = 512                 # 0 to 1023, as the Uno last read it while the slider touched the line
touching = True
smooth = 512               # what the circle shows: it follows knob, like a real knob, without jumps
EASE = 0.2                 # how far smooth moves towards knob each frame: smaller is steadier but slower
STEP = 30                  # the most smooth moves in one frame: a sudden jump becomes a quick glide
LIFTED = 10                # with 1 MΩ from A0 to GND, a lifted slider reads below this; the knob stays put
pressed = False


def setup():
    global link, started
    f.size(640, 480)
    try:
        link = serial.Serial(PORT, 115200, timeout=0)
    except serial.SerialException:
        link = None
    started = f.millis()


def listen():
    """Take every whole line the Uno has sent since the last frame."""
    global heard, ready, waiting, knob, touching, pressed
    heard += link.read(link.in_waiting)
    *lines, heard = heard.split(b"\n")
    for line in lines:
        words = line.decode(errors="replace").split()
        if words[:1] == ["READY"]:
            ready = True
        elif len(words) == 2 and words[0] == "A0":
            reading = int(words[1])
            touching = reading >= LIFTED
            if touching:
                knob = reading
            waiting = False
        elif len(words) == 2 and words[0] == "WIRE":
            pressed = words[1] == "1"
    # Opening the port restarts an Uno, so READY comes after about two seconds.
    # A board that does not restart never says it: go ahead anyway.
    if f.millis() - started > 3000:
        ready = True


def ask():
    """One question at a time: ask again when the answer has come, or after half a second."""
    global waiting, asked_at
    if ready and (not waiting or f.millis() - asked_at > 500):
        link.write(b"READ A0\n")
        waiting = True
        asked_at = f.millis()


def draw():
    global knob, smooth, pressed
    if link:
        listen()
        ask()
    else:
        knob = round(f.map_range(f.mouse_x, 0, f.width, 0, 1023, clamp=True))
        pressed = f.is_mouse_pressed
    smooth = smooth + f.constrain((knob - smooth) * EASE, -STEP, STEP)

    f.background("black")
    size = f.map_range(smooth, 0, 1023, 20, 400)
    hue = f.map_range(smooth, 0, 1023, 0, 300)
    if pressed:
        f.fill(f.hsb(hue, 80, 95))
    else:
        f.no_fill()
    f.stroke(f.hsb(hue, 80, 95))
    f.stroke_width(8)
    f.circle(f.width / 2, f.height / 2, size)

    f.no_stroke()
    f.fill("white")
    f.text_size(20)
    f.text("knob " + str(knob), 20, 16)
    if link is None:
        f.text("No board: the mouse is the knob", 20, 44)
    elif not ready:
        f.text("Waiting for the Uno...", 20, 44)
    elif not touching:
        f.text("Lifted: the knob stays where you left it", 20, 44)


f.run(fps=30)
