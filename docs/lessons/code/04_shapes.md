# Lesson 4: Shapes

*Drawing · 10 minutes*

**You will make** a rectangle, a circle and an oval.

**Open it:** [the sketch, `04_shapes.py`](../../../examples/lessons/code/04_shapes.py)

## Change it

Press Run after each change.

1. On the `f.rect` line, change `40` to `200`. Which way did the rectangle move?
   <!-- step change anchor="f.rect(" old="40" praise="The rectangle moved." -->
2. Make the circle's `100` bigger.
   <!-- step change anchor="f.circle(" old="100" praise="The circle is a new size." -->
3. Give the oval the same width and height. What shape do you get?
   <!-- step change anchor="f.ellipse(" old="160, 80" praise="The oval changed shape." -->

## Why it works

Each shape is a **call**: a name, then numbers in brackets. The first two numbers are the x and y you met in
lesson 3. The others say how big the shape is.

- `f.rect(40, 60, 160, 100)` draws a rectangle. `40, 60` is its top-left corner. `160, 100` is how wide and how
  tall it is.
- `f.circle(320, 110, 100)` draws a circle. `320, 110` is its middle. `100` is how wide it is.
- `f.ellipse(520, 110, 160, 80)` draws an oval: its middle, then its width and its height.

`f.fill("skyblue")` picks the colour for the shapes after it, until you pick another.

## Look again: make one thing lead

A picture is not only a collection of shapes. Their sizes and places affect which one you notice first.

1. Keep the three shapes, but make the circle much bigger. Run the sketch.
2. Make the circle small again. Move the rectangle closer to it.
3. Try making one shape much bigger than the others. Which shape do you notice first now?

Change one thing at a time: size first, then position. Compare the versions. You are beginning to create **emphasis**:
one part of a picture becomes more noticeable than the others.

## Your turn

Draw a face: a big circle, two small circles for eyes, and a wide oval for a mouth. Try changing the size and spacing
of the eyes. Which version gives the face the expression you want?

## Next

**[Lesson 5: Mix your own colours →](05_colour.md)**

Look it up: [Shapes in the guide](../../guide/03_shapes.md) · [The basic shapes, in the gallery](../../gallery/README.md#the-basic-shapes)
{: .fg-lookup }
