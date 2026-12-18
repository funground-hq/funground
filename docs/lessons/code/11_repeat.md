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

## Look again: repetition makes a rhythm

A loop repeats a rule. Your eye sees that rule too: regular spacing can feel steady; closer spacing can feel busy.
The gaps are part of the pattern.

1. Run the row with `75` as the spacing. Notice the beat it makes.
2. Change `75` to `55`. Do the circles feel more crowded?
3. Change it to `90`. Does the row feel more open?

Now try making a pause in the middle. Use two loops, one for the first four circles and one for the last four:

```python
for i in range(4):
    f.circle(60 + i * 75, 200, 50)

for i in range(4, 8):
    f.circle(85 + i * 75, 200, 50)
```

The second group starts further along, leaving a wider gap between the groups. The rule is still repeated, but the
pause changes the rhythm.

## Your turn

Add a second row of circles at y 300, in another colour. Give it a different spacing. Compare the two rows:
which feels calmer, and which feels busier? Try leaving a wider gap in one row.

## Next

**[Lesson 12: Your own function →](12_your_own_function.md)**

Look it up: [Shapes in the guide](../../guide/03_shapes.md) · [Confetti, in the gallery](../../gallery/README.md#confetti)
{: .fg-lookup }
