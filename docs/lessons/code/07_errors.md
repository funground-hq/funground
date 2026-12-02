# Lesson 7: When something goes wrong

*Play · 10 minutes*

**You will** break the sketch from lesson 6 on purpose, three ways, read what Python says, and fix it.

**Open it:** [the sketch from lesson 6, `06_setup_and_draw.py`](../../../examples/lessons/code/06_setup_and_draw.py)

## Change it

Press Run after each change. Read the message, then fix it before the next one.

1. Delete the four spaces before `f.size(640, 400)`, so the line starts at the left edge.
   <!-- step error error="IndentationError" praise="That is an IndentationError. Read its last line." -->
2. Put the spaces back. Now change `f.circle` to `f.circel`.
   <!-- step error error="AttributeError" praise="That is an AttributeError, and Python guessed what you meant." -->
3. Put it back. Now change `"gold"` to `"goldd"`.
   <!-- step error error="ValueError" praise="That is a ValueError: funground does not know that colour." -->

## Why it works

When Python cannot go on, it stops and shows an **error**. The message can be long. Read its **last line**
first. It says what kind of error it is, and what went wrong.

1. `IndentationError: expected an indented block after function definition on line 4`. The lines that belong to
   `setup()` must be indented. Python found a line that was not.
2. `AttributeError: module 'funground' has no attribute 'circel'. Did you mean: 'circle'?` funground has no
   `circel`. Python even guesses what you meant.
3. `ValueError: unknown colour 'goldd'`. funground does not know that colour. The message shows the kinds of
   colour it does know.

An error is not a disaster. It is Python telling you where to look. Most errors are a small typing slip, and the
message often names the line.

In lesson 6 you deleted `f.run()`, and the sketch never started. funground noticed that too, and said so.

## Your turn

Make a mistake of your own: delete a bracket, or a quote mark. Read the last line, and fix it.

## Next

**[Lesson 8: Things that move →](08_things_that_move.md)**

Look it up: [When something goes wrong, in the guide](../../guide/errors.md)
{: .fg-lookup }
