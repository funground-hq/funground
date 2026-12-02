# Lesson 10: Remember a value

*Python · 15 minutes*

**You will make** a ball that bounces from side to side, for ever.

**Open it:** [the sketch, `10_remember.py`](../../../examples/lessons/code/10_remember.py)

## Change it

Press Run after each change.

1. Change `speed = 5` at the top to `speed = 12`. Then change the two `5`s at the bottom to `12` as well.
   <!-- step change anchor="speed = " old="5" praise="The ball has a new speed." -->
2. Change `x = 60` to `x = 300`. Where does the ball start?
   <!-- step change anchor="x = " old="60" praise="The ball starts in a new place." -->
3. Change `610` to `400`. Where does the ball turn round now?
   <!-- step change anchor="if x >" old="610" praise="The ball turns round in a new place." -->

## Why it works

In lesson 8, `x` was worked out again from `f.frame_count` in every frame. Here the ball must **remember**
where it is and which way it is going, from one frame to the next.

- `x = 60` and `speed = 5` are made at the top, outside `draw()`. So they are not forgotten when a frame ends.
- `global x, speed` tells `draw()` that it may change those two. Without it, Python would make a new `x` inside
  `draw()` each frame.
- `x = x + speed` takes the old `x`, adds the speed, and keeps the answer as the new `x`. So the ball moves 5
  pixels each frame.
- The two `if`s from lesson 9 turn it round. Near the right edge the speed becomes `-5`, so `x` gets smaller each
  frame and the ball goes left. Near the left edge the speed becomes `5` again.

## Your turn

Give the ball a colour, then make it bounce up and down instead of across. Hint: you need a `y`, and edges at the
top and the bottom.

## Next

**[Lesson 11: Repeat with for →](11_repeat.md)**

Look it up: [Animation and time in the guide](../../guide/07_animation_and_time.md) · [Bounce, in the gallery](../../gallery/README.md#bounce)
{: .fg-lookup }
