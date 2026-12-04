# Board lesson 3: Make a switch from two wires

*Board · 20 minutes*

**You will** make the board feel a touch, first with two wires and then with a push button.

**Open it:** [the sketch, `03_wire.py`](../../../examples/lessons/board/03_wire.py)

## What you need

- The board with `line_link` on it, from [lesson 1](01_hello.md)
- 2 jumper wires
- For the second part: a push button and a small breadboard

## Wire it: two wires

![An Arduino Uno with a yellow wire in pin 2 and a black wire in GND. The free ends of the two wires are close together.](images/two_wires.png)

1. Push one wire into the hole marked **2**, in the top row.
2. Push the other wire into a hole marked **GND**, in the bottom row.
3. Leave the other ends free.

## Run it

1. Open the sketch in Play. Press **Run**, then **Connect**, and choose your board.
2. Wait two seconds.
3. Touch the two free metal ends together. Then pull them apart.

You should see a grey circle turn green while the wires touch.

## Change it

1. Change `"limegreen"` to another colour.
2. Change the last number in `f.circle(320, 200, 200)` to `350`. How big is the circle now?
3. Take the `f.background("black")` line out. What does the canvas remember now?

## How it works

Electricity only moves when it has a whole path to travel, from a pin and back to GND. The path is called a
**circuit**. With the ends apart, there is a gap in the path, and nothing moves. When the ends touch, the path is
whole. The board feels that on pin 2.

`line_link` watches pin 2 all the time. When the path closes, the board sends the note `WIRE 1` by itself. When it
opens, the board sends `WIRE 0`. Nobody has to ask.

In the sketch, `board.listen()` reads those notes and keeps `board.wire` up to date: `True` while the wires touch,
`False` when they are apart. The `if` uses it to choose the colour.

A **switch** is anything that closes and opens a gap in a circuit. Your two wire ends are the simplest switch there is.

## Wire it: a push button

Holding two wires is fiddly. A push button does the same job with one finger.

![An Arduino Uno and a small breadboard with a push button across its middle gap. A yellow wire goes from pin 2 to the column of the button's top left leg. A black wire goes from GND to the column of its bottom right leg.](images/push_button.png)

A **breadboard** holds parts without glue. Inside it, the five holes of one column are joined together, on each side
of the middle gap. So a wire in the same column as a button's leg touches that leg.

1. Press the button into the breadboard so that it sits across the middle gap, two legs on each side.
2. Move the yellow wire's free end into the column of the button's **top left** leg.
3. Move the black wire's free end into the column of its **bottom right** leg.

Press the button. The circle turns green, just as before. Inside the button, pressing joins the two legs.

## When nothing happens

- **The circle never turns green.** Check that the wires are in **2** and **GND**, pushed all the way in.
- **It is green all the time.** With the button: turn it a quarter turn and put it back. Its legs are joined in
  pairs, and the wrong way round the two wires are always joined.
- **It flickers.** Hold the wire ends firmly. A shaky touch is many quick touches.

## Your turn

Count the touches. Make a variable `count`, add 1 to it each time `board.wire` changes from `False` to `True`, and
draw the number with `f.text`. Hint: you need to remember what `board.wire` was in the frame before
([lesson 10](../code/10_remember.md)).

## Next

**[Board lesson 4: Make a knob from a pencil line →](04_knob.md)**
