# Lesson 3: Shapes

**You will make** a rectangle, a circle and an oval.

**Open it:** [the sketch, `03_shapes.py`](../../../examples/lessons/code/03_shapes.py)

## Change it

Press Run after each change.

1. On the `f.rect` line, change `40` to `200`. Which way did the rectangle move?
2. Make the circle's `100` bigger.
3. Give the oval the same width and height. What shape do you get?

## Why it works

Each shape is a **call**: a name, then numbers in brackets. The numbers say where the shape goes and how big it
is.

- `f.rect(40, 60, 160, 100)` draws a rectangle. The first two numbers say where its top-left corner is. The last
  two say how wide and how tall it is.
- `f.circle(320, 110, 100)` draws a circle. The first two numbers say where its middle is. The last one says how
  wide it is.
- `f.ellipse(520, 110, 160, 80)` draws an oval. Its middle, then its width and its height.

`f.fill("skyblue")` picks the colour for the shapes after it, until you pick another.

The picture is 640 wide and 400 tall. The top-left corner is 0, 0. Numbers go up to the right and down.

## Your turn

Draw a face: a big circle, two small circles for eyes, and a wide oval for a mouth.

## More

- Guide: [Shapes](../../guide/03_shapes.md)
- Gallery: [The basic shapes](../../gallery/README.md#the-basic-shapes) also draws lines and dots.
- Next: [Lesson 4, Colour](04_colour.md)
