# Board lesson 4: Make a knob from a pencil line

*Board · 30 minutes*

**You will** draw a knob with a pencil, and turn a circle on the canvas with it.

**Open it:** [the sketch, `04_knob.py`](../../../examples/lessons/board/04_knob.py)

## What you need

- The board with `line_link` on it, from [lesson 1](01_hello.md)
- 3 jumper wires
- A soft pencil, marked 6B, 7B or 8B, and a piece of paper
- A 1 kΩ resistor. Its stripes are brown, black and red.
- Sticky tape, or two paper clips, to hold wires on the paper

## Wire it

![An Arduino Uno above a strip of pencil shading on paper. A red wire goes from 5V through a resistor to the left end of the strip. A black wire goes from GND to the right end. A yellow wire goes from A0 to the middle of the strip, with arrows showing that it slides.](images/pencil_knob.png)

1. Shade a strip on the paper, about 10 cm long and 1 cm wide. Press hard and go over it until no white shows.
2. Join **5V** to one leg of the resistor. Tape the resistor's other leg flat on the **left end** of the strip.
3. Push a wire into **GND**, and tape its free end flat on the **right end** of the strip.
4. Push a wire into **A0**. Hold its free end. This is your slider.

The resistor is there for safety. If the 5V and GND wires ever touch, it keeps the electricity small.

## Run it

1. Open the sketch in Play. Press **Run**, then **Connect**, and choose your board.
2. Wait two seconds.
3. Press the slider on the strip and slide it slowly from one end to the other.

You should see the circle grow and change colour, and the number at the top change. It is near 1023 at the 5V end and
near 0 at the GND end.

## Change it

1. Change `knob / 3` to `knob / 2`. What changes?
2. Change `f.circle(320, 240,` to `f.circle(knob / 2 + 60, 240,`. Now what does the knob move?
3. Change `knob / 4` to `200`. Which thing stops changing?

## How it works

Pencil lead is made of **graphite**, and graphite lets a little electricity through. Not easily, though: the longer
the path through it, the less gets through.

Your strip has 5V at one end and GND at the other. Along the strip, the electricity falls step by step, from 5 volts
down to 0. The slider wire tells the board how much there is at the place it touches. Near the 5V end it is a lot.
Near the GND end it is almost none.

Pin **A0** is a measuring pin. The board turns what it feels there into a number from 0 to 1023.

In the sketch, `board.read("A0")` asks the board for that number, again and again, and gives you the latest answer.
The sketch keeps it in `knob`, and uses it three times: for the colour, for the size, and for the words at the top.

`f.hsb(knob / 4, 80, 95)` makes a colour from a place on the colour wheel, from 0 to 360. `knob / 4` goes from 0 to
about 255, so the knob travels most of the way round the wheel.

A real volume knob works the same way. Inside it is a strip that lets a little electricity through, and a slider
that moves along it.

## When nothing happens

- **The number stays near 512.** The board has not answered yet. Check Connect, and wait two seconds.
- **The number jumps about.** Press the slider flat and firmly. Shade the strip darker. Pencil contact is shaky.
- **The number hardly changes.** Check that the taped wire ends really touch the pencil strip.
- **The number wanders when you lift the slider.** That is normal. A measuring pin that touches nothing picks up
  stray electricity from the air.

## Your turn

Add the push button from [lesson 3](03_wire.md), on pin 2. Use `board.wire` to fill the circle only while the button
is held, and draw just its outline the rest of the time. Hint: `f.no_fill()` and `f.stroke()`.

## Next

You have used a light, a switch and a knob. Now mix them: a game where the knob moves a bat, or a drawing machine
where the knob chooses the colour and the button stamps a shape.

**[Back to the lessons →](../README.md)**
