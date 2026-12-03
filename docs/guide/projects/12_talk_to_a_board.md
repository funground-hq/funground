# Project 12: Talk to a board

A sketch does not have to stay on the screen. In this project your sketch talks to an **Arduino Uno**, a small board
with pins you can join wires to. First a click in your sketch turns on a light on the board. Then a wire, and a push
button, on the board change your sketch. Last, a line drawn with a pencil becomes a knob that sets a circle's size
and colour. You will learn how a sketch and a board send each other lines of text.

> **Being checked.** The pencil knob (stage 3) ran on a real Uno from Play on 1 December 2026. The light and the wire
> sketches (stages 1 and 2) talk to the same board program but have not yet been run on a real board.

Funground has no board commands of its own. The sketch uses a separate library called **pyserial** (`import serial`).
In Play it is already there. On your computer you install it yourself.

## What you need

| Part | Notes |
|---|---|
| Arduino Uno R3 and its USB cable | Some cables only charge and carry no data |
| 3 jumper wires | |
| A push button | The small four-pin kind, and a breadboard to hold it |
| A soft pencil (6B to 8B) and paper | For the knob |
| A 1 kΩ resistor | For the knob: it keeps the current small |

Ask an adult to help the first time. The Uno runs from the USB cable at 5 volts, which is safe to touch. Stand the
board on a piece of card, not on metal.

## Put the program on the board

A board runs one program, and it keeps it when the power goes off. Ours is called `line_link`. It is in
`examples/make/board/line_link/`. You put it on the board once, and it serves all three stages.

1. Install the free **Arduino IDE** on a computer, with an adult.
2. Open `line_link.ino` in it. Choose the board *Arduino Uno* and its port.
3. Press **Upload**. The board's lights flicker, then it is ready.

`line_link` listens for lines of text from the computer and answers each one:

| Your sketch sends | The Uno does | The Uno answers |
|---|---|---|
| `HELLO` | nothing | `UNO line_link 1` |
| `LED 1` or `LED 0` | turns its "L" light on or off | `OK LED 1` |
| `READ A0` | measures pin A0 | `A0 512` (a number from 0 to 1023) |

It also says `WIRE 1` by itself when a wire joins pin 2 to GND, and `WIRE 0` when the wire comes off.

## Run a sketch

The three sketches are in `examples/make/board/`: `light.py`, `wire.py` and `knob.py`.

- **In Play**, on a computer, in Chrome or Edge: paste the sketch, press Run, press **Connect** and choose the Uno.
  A phone's browser cannot reach a board.
- **On your computer:** install the serial library once, `python -m pip install pyserial`. Set `PORT` at the top of
  the sketch to your board's port, such as `"COM4"` on Windows. The Arduino IDE shows the port's name.

Only one program can use the board at a time. Close the Arduino IDE's Serial Monitor first.

With no board, each sketch still runs, and the mouse stands in. Try that first.

## How it works

**Opening the link.** `serial.Serial(PORT, 115200, timeout=0)` opens the cable to the board. 115200 is the speed, in
bits a second. Both ends must use the same speed. `timeout=0` means "do not wait": a sketch draws many frames a
second and must never stop to wait for the board.

**Sending.** `link.write(b"LED 1\n")` sends one line. The `b` makes the text into bytes, which is what a cable
carries. `\n` ends the line: the board acts when it sees it.

**Listening.** Text from the board arrives in pieces, not in whole lines. Each frame the sketch adds what has arrived
to what it already has, then takes out the whole lines and keeps the unfinished end for the next frame:

```py
heard += link.read(link.in_waiting)
*lines, heard = heard.split(b"\n")
```

**The board restarts.** Opening the link restarts an Uno. It takes about two seconds before it listens, so a click in
the first two seconds does nothing.

## Stage 1: a light

Run `light.py` and click in the window. The window turns gold and the small light marked **L** on the board comes on.
Click again and both go dark. Nothing is wired: the light is part of the board.

```py
def mouse_pressed():
    global lit
    lit = not lit
    if link:
        link.write(b"LED 1\n" if lit else b"LED 0\n")
```

## Stage 2: a wire and a button

Push one jumper wire into the hole marked **2** and another into a hole marked **GND**. Run `wire.py`. Touch the two
free ends together: the window turns green and counts a touch. A wire you touch is the simplest switch there is.

Now put the push button across the middle gap of the breadboard. Join one of its corners to pin 2 and the corner
diagonally opposite to GND. Pressing the button joins them, just as touching the wires did.

```py
if len(words) == 2 and words[0] == "WIRE":
    touch(words[1] == "1")
```

## Stage 3: a pencil knob

Pencil lead carries a little electricity, and a longer line carries less. That makes a pencil line a knob.

1. Shade a strip about 10 cm by 1 cm with the soft pencil, until no white shows.
2. Join the **5V** pin to one end of the strip, through the 1 kΩ resistor.
3. Join **GND** to the other end.
4. Push a wire into **A0** and press its free end on the strip. This is the slider.
5. Leave the push button on pin 2, as in stage 2.

Run `knob.py` and slide the wire along the strip. The circle grows and changes colour. Hold the button and the circle
fills in. The sketch asks `READ A0` again and again, one question at a time, and the Uno answers with a number from
0 (the GND end) to 1023 (the 5V end).

A pencil contact shakes, so the sketch does not jump to each reading. It moves a part of the way each frame, as a
real knob turns:

```py
smooth = smooth + f.constrain((knob - smooth) * EASE, -STEP, STEP)
```

## When nothing happens

- **"No board found".** On your computer, check `PORT`. In Play, press Connect and choose the board.
- **The port is busy.** Close the Serial Monitor and any other page or program that uses the board.
- **The light does not change.** Wait two seconds after the sketch starts, then click. Check that `line_link` is on
  the board: upload it again.
- **The button does nothing.** Use two corners that are diagonally opposite. Turn the button a quarter turn.
- **The knob jumps about.** Shade the strip darker, and press the slider wire flat on it.

## Challenge cards

- **Blink.** Make the light blink once a second by itself. Hint: `f.millis()`.
- **Morse.** Hold the button for a short or a long time, and show a dot or a dash.
- **Two readings.** Ask `READ A0` and `READ A1` in turn, and use a second pencil strip for the circle's colour.
- **A game.** Use the knob to move a bat, and the button to serve.
