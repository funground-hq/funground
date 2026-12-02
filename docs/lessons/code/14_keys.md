# Lesson 14: Keys

*Python · 15 minutes*

**You will make** a ball that you move with the arrow keys.

**Open it:** [the sketch, `14_keys.py`](../../../examples/lessons/code/14_keys.py)

## Change it

Press Run after each change. Then click the picture, so the keys go to the sketch and not into your code. Hold
the left and right arrow keys. If the ball goes off the edge, hold the other key to bring it back.

1. In `x = x + 4`, change `4` to `12`. Which way is the ball faster now?
   <!-- step change anchor="x = x +" old="4" praise="Now the ball is faster going right." -->
2. Change `"left"` to `"a"`. Now which key moves the ball left?
   <!-- step change anchor="f.key_down(" old='"left"' praise="The a key moves the ball left now." -->
3. Change `x = 320` at the top to `x = 600`. Where does the ball start?
   <!-- step change anchor="x = " old="320" praise="The ball starts near the right edge." -->

## Why it works

`f.key_down("left")` asks: is the left arrow key held down, right now? The answer is `True` or `False`, so it
fits in an `if`.

- `draw()` runs about 60 times a second. While you hold a key, the `if` is true in every frame, so `x` changes by
  4 every frame. That is why the ball glides.
- `x` is made at the top and changed in `draw()`, so it needs `global x`, as in lesson 10.
- A letter key is its own name: `"a"`, `"b"`, `"z"`. The arrows are `"left"`, `"right"`, `"up"` and `"down"`.
  The space bar is `" "`.

## Your turn

Make the up and down arrows move the ball too. Hint: you need a `y`, made at the top, and `global x, y`.

Then stop the ball at the edges, with two `if`s as in lesson 10: if `x` is more than 615, make it 615.

## Next

**[Lesson 15: Make your own →](15_make_your_own.md)**

Look it up: [Interaction in the guide](../../guide/10_interaction.md) · [Move with the keyboard, in the gallery](../../gallery/README.md#move-with-the-keyboard)
{: .fg-lookup }
