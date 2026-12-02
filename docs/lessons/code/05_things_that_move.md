# Lesson 5: Things that move

**You will make** a ball that rolls across the picture.

**Open it:** [the sketch, `05_things_that_move.py`](../../../examples/lessons/code/05_things_that_move.py)

## Change it

Press Run after each change.

1. Change `3` to `10`. Then try `1`.
2. Change `200` to `100`. Where does the ball roll now?
3. Swap the two: write `f.circle(200, x, 60)`. Which way does it go?

## Why it works

`draw()` does not run once. It runs again and again, about 60 times a second. Each run draws one **frame**, like
one page of a flip book.

`f.frame_count` counts the frames: 0, 1, 2, 3 and so on. The line `x = f.frame_count * 3` makes a **variable**
called `x`, which is a name for a number. Each frame, `x` is 3 more than before, so the ball is drawn 3 steps
further on.

`f.background("navy")` paints over the last frame first. So you see one ball moving, not a trail.

The ball rolls off the edge and does not come back. In the next lesson it will bounce.

## Your turn

Take out the `f.background` line and run it. What do you see? Put it back, then make a second ball that rolls
lower down and faster.

## More

- Guide: [Animation and time](../../guide/07_animation_and_time.md)
- Gallery: [setup() once, draw() every frame](../../gallery/README.md#setup-once-draw-every-frame) also counts frames.
