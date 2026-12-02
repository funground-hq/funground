# Lesson 5: Mix your own colours

*Drawing · 10 minutes*

**You will make** three circles that overlap. One has a colour name, one a colour you mix, and one you can see
through.

**Open it:** [the sketch, `05_colour.py`](../../../examples/lessons/code/05_colour.py)

## Change it

Press Run after each change.

1. On the blue circle's colour line, change `0, 120, 255` to `0, 200, 0`. What colour is it now?
   <!-- step change anchor="f.fill(" nth="2" old="0, 120, 255" praise="You mixed a new colour." -->
2. Change it to `255, 255, 0`. Which two colours make yellow on a screen?
   <!-- step edit praise="Red and green make yellow on a screen." -->
3. On the last colour line, change `140` to `255`. Then try `40`.
   <!-- step change anchor="f.fill(" nth="3" old="140" praise="The yellow circle is more or less see-through now." -->

## Why it works

You have used colour names since lesson 1. You can also mix any colour from three numbers: **red, green and
blue**. Each goes from 0 to 255. `0, 120, 255` is no red, some green and all the blue there is. `0, 0, 0` is
black and `255, 255, 255` is white.

A **fourth number** says how solid the colour is. 255 is solid. Smaller numbers let you see through it.

`f.no_stroke()` turns off the outline, so the circles have no edge.

## Your turn

Make the three circles red, green and blue, each a little see-through. Look at the colours where they overlap.

## Next

**[Lesson 6: A sketch that keeps drawing →](06_setup_and_draw.md)**

Look it up: [Colour in the guide](../../guide/04_colour.md) · [Four ways to say a colour, in the gallery](../../gallery/README.md#four-ways-to-say-a-colour)
{: .fg-lookup }
