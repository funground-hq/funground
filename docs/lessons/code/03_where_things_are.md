# Lesson 3: Where things are

*Drawing · 10 minutes*

**You will make** dots at the corners and in the middle of the picture, and learn to put a dot anywhere.

**Open it:** [the sketch, `03_where_things_are.py`](../../../examples/lessons/code/03_where_things_are.py)

## Change it

Press Run after each change.

1. The blue dot is at `600, 50`, near the top right. Change it to `40, 360`. Where did it go?
   <!-- step change anchor="f.circle(" nth="4" old="600, 50" praise="The blue dot moved." -->
2. Change `f.size(640, 400)` to `f.size(400, 400)`. What happened to the picture, and to the dot at `640, 400`?
   <!-- step change anchor="f.size(" old="640, 400" praise="The canvas changed size." -->
3. Put it back to `640, 400`. Then add a line `f.circle(640, 0, 40)`. Which corner is that?
   <!-- step edit praise="A new dot. Which corner is it in?" -->

## Why it works

The picture is called the **canvas**. `f.size(640, 400)` makes it 640 **pixels** wide and 400 tall. A pixel is
one tiny square of the screen.

Every place on the canvas has two numbers:

- **x** says how far across. It starts at 0 on the left and grows to the right.
- **y** says how far down. It starts at 0 at the top and grows downwards.

So `0, 0` is the top-left corner, `320, 200` is the middle, and `640, 400` is the bottom-right corner. In maths
lessons y often grows upwards; on a screen it grows down.

This sketch runs from top to bottom, once. `f.show()` at the end shows the picture.

## Look again: the same dot, a different place

The dot stays the same size and colour, but its place changes how it feels in the picture.

1. Draw a dot at `(320, 200)`, in the middle.
2. Draw the same dot at `(80, 80)`, near a corner.
3. Draw it at `(560, 320)`, near the opposite edge.

Use the same size for all three. Compare the space around each dot. Which one feels quiet? Which one feels as if
it is about to move off the page? There is no single right answer: notice what the position does.

## Your turn

Put a dot in each of the four corners, and one halfway along the top edge. Then choose one dot and move it.
Keep its size the same. What changed because of its new position?

## Next

**[Lesson 4: Shapes →](04_shapes.md)**

Look it up: [The sketch in the guide](../../guide/02_the_sketch.md) · [Where things are: a map of the canvas, in the gallery](../../gallery/README.md#where-things-are-a-map-of-the-canvas)
{: .fg-lookup }
