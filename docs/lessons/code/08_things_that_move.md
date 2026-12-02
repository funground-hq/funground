# Lesson 8: Things that move

*Python · 10 minutes*

**You will make** a ball that rolls across the picture by itself.

**Open it:** [the sketch, `08_things_that_move.py`](../../../examples/lessons/code/08_things_that_move.py)

## Change it

Press Run after each change.

1. Change `3` to `10`. Then try `1`.
   <!-- step change anchor="frame_count" old="3" praise="The ball has a new speed." -->
2. Change `200` to `100`. Where does the ball roll now?
   <!-- step change anchor="f.circle(" old="200" praise="The ball rolls along a new line." -->
3. Swap the two: write `f.circle(200, x, 60)`. Which way does it go?
   <!-- step edit praise="Now x says how far down, so the ball falls." -->

## Why it works

`f.frame_count` counts the frames `draw()` has drawn: 0, 1, 2, 3 and so on.

The line `x = f.frame_count * 3` makes a **variable** called `x`. A variable is a name for a number. Each frame,
`x` is 3 more than the frame before, so the ball is drawn 3 pixels further to the right.

The ball rolls off the edge and does not come back. In lesson 10 it will bounce.

## Your turn

Make a second ball that rolls lower down and faster.

## Next

**[Lesson 9: Choose with if →](09_choose.md)**

Look it up: [Animation and time in the guide](../../guide/07_animation_and_time.md) · [Bounce, in the gallery](../../gallery/README.md#bounce)
{: .fg-lookup }
