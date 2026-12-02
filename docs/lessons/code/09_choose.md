# Lesson 9: Choose with if

*Python · 10 minutes*

**You will make** a circle that follows your mouse and changes colour when it crosses the middle.

**Open it:** [the sketch, `09_choose.py`](../../../examples/lessons/code/09_choose.py)

## Change it

Press Run after each change, and move the mouse from left to right.

1. Change `320` to `100`. Where does the colour change now?
   <!-- step change anchor="if " old="320" praise="The colour changes in a new place." -->
2. Change `<` to `>`. What happened to the colours?
   <!-- step change anchor="if " old="<" praise="The question is the other way round now." -->
3. Change `f.mouse_x` on the `if` line to `f.mouse_y`, and `320` to `200`. Now move the mouse up and down.
   <!-- step edit praise="Now the question is about up and down." -->

## Why it works

`if` lets a sketch **choose**. The line `if f.mouse_x < 320:` asks a question: is the mouse's x less than 320?
That is, is the mouse on the left half?

- If the answer is yes, Python runs the lines under the `if`. They are indented four more spaces.
- If the answer is no, it runs the lines under `else:` instead.

`<` means "less than" and `>` means "more than". The line under both, `f.circle(...)`, is not indented under
either, so it always runs.

Because `draw()` runs every frame, the question is asked again every frame, wherever the mouse is now.

## Your turn

Make the circle big on the left half and small on the right half. Hint: use a different number in
`f.circle` under the `if` and under the `else`.

## Next

**[Lesson 10: Remember a value →](10_remember.md)**

Look it up: [Interaction in the guide](../../guide/10_interaction.md)
{: .fg-lookup }
