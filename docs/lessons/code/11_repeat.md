# Lesson 11: Repeat with for

*Python · 10 minutes*

**You will make** a row of eight circles from one line that draws a circle.

**Open it:** [the sketch, `11_repeat.py`](../../../examples/lessons/code/11_repeat.py)

## Change it

Press Run after each change.

1. Change `8` to `4`. Then try `20`. Where did the extra circles go?
   <!-- step change anchor="range(" old="8" praise="A new number of circles." -->
2. Put back `8`, then change `75` to `40`.
   <!-- step change anchor="i * " old="75" praise="The circles are a new distance apart." -->
3. Change `200` to `100 + i * 30`. What shape does the row make now?
   <!-- step change anchor="f.circle(" old="200" praise="Each circle is lower than the one before." -->

## Why it works

`for i in range(8):` is a **loop**. It runs the indented line under it 8 times.

Each time round, `i` is a different number: 0 the first time, then 1, 2, and up to 7. So `60 + i * 75` is 60,
then 135, then 210, and so on. Each circle is 75 pixels to the right of the one before.

Without a loop you would need eight `f.circle` lines. With a loop, changing one number gives you 4 circles or 400.

## Your turn

Add a second loop under the first one that draws a second row of circles at y 300, in another colour.

## Next

That is the end of the first eleven lessons. More are coming: your own function, then the mouse and keys, and a
sketch of your own from an empty file.

Look it up: [Shapes in the guide](../../guide/03_shapes.md) · [Confetti, in the gallery](../../gallery/README.md#confetti)
{: .fg-lookup }
