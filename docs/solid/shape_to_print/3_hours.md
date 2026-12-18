# 3 hours: a leaf from another program

> **Not yet released.** The `solid` names follow D-222, the maintainer's choice of the solid library's names, 17 Dec 2026. [Both paths](README.md). Do the
> [30-minute page](30_minutes.md) first: this one uses its five steps.

You will bring in a drawing made in another program, at its true size, and make two things from it: a coaster with
the leaf pressed in, and a *lithophane*, a thin plate that shows the leaf when you hold it up to a light. Before
each step you write down a prediction; the sketch then prints the answer, and you explain any difference.

![A green coaster with a leaf pressed into it, and an ivory plate with the leaf raised on it](../images/leaf_set.png)

The worked answers are [`examples/make/solid/leaf_set.py`](../../../examples/make/solid/leaf_set.py). Try each step
yourself first; then run it and compare. A test runs it, so its answers below stay true.

| Step | You use | You predict | About |
|---|---|---|---|
| 1 | `svg_shape` | the leaf's size | 20 min |
| 2 | `stamp` | how much plastic pressing takes away | 40 min |
| 3 | `lithophane` | how thick the plate is where it is light, and where dark | 40 min |
| 4 | `check` | which of three parts fails, and why | 30 min |
| 5 | `solid.save([...])`, the slicer | how the parts arrive in the slicer | 50 min |

## 1. A drawing at its true size

Open [`leaf.svg`](../../../examples/make/solid/leaf.svg) in a text editor. Its first line says
`width="40mm" height="24mm" viewBox="0 0 40 24"`: a page 40 mm by 24 mm, with one unit to the millimetre. The leaf
is a green path of two curves, and a thin white bar down its middle is the vein. White is paper, so the vein is a
slot cut through the leaf.

**Predict.** The leaf runs from x = 2 to x = 38. Each curve is pulled 18 mm away from the middle line at y = 12,
by a control point at y = −6 or y = 30. A curve of this kind (a quadratic Bézier) reaches **half** as far as its
control point. How wide and high is the leaf?

```py
leaf = solid.svg_shape("leaf.svg")
x, y, width, height = leaf.bounds()
```

**Answer.** `1. the leaf is 36.0 x 18.0 mm`. 38 − 2 = 36 wide; each curve reaches 9 mm from the middle, so 18 high.
The file said millimetres, so `svg_shape` needs no width. A file in pixels would come in with a warning of the size
it guessed; give it `width=` then.

## 2. Pressed into a coaster

`coaster.stamp(leaf, 1, "pressed")` presses the leaf 1 mm into the top of a coaster 90 mm across. The other two
ways are `"raised"` (it stands 1 mm up) and `"through"` (it cuts right through).

**Predict.** Pressing 1 mm deep takes away the leaf's area times 1 mm. Each curved half of the leaf is a parabola
segment, whose area is ⅔ × base × height: ⅔ × 36 × 9 = 216 mm². The vein is 24 × 1.2 = 28.8 mm². What is the area?

**Answer.**

```
2. its area is 401.0 mm²; pressing it 1 mm deep takes away 401.0 mm³
```

The formula says 2 × 216 − 28.8 = **403.2 mm²**; the sketch measures **401.0**, 0.5% less. **Explain** it: a
computer draws a curve as many short straight lines. Each line cuts the corner off a little piece of the curve, so
the drawn leaf is slightly smaller than the true one. The two measures agree with each other (401.0 mm² of leaf
takes 401.0 mm³ away), which shows `stamp` cut exactly the leaf, 1 mm deep.

## 3. A leaf that glows

A lithophane is thin where the picture is light, so light shines through, and thick where it is dark. The sketch
draws the leaf white on black into a picture 240 × 144 pixels, 6 pixels to the millimetre, and makes it 60 mm wide:

```py
window = solid.lithophane(picture, 60)
```

**Predict.** `lithophane` makes white 0.8 mm thick and black 3.0 mm, unless you say otherwise. How thick is the
plate in the middle of the leaf, and in a corner? (The sketch cuts a thin column at each point and measures it.)

**Answer.** `3. the window is 0.8 mm thick at the leaf and 3.0 mm at the corner`. The leaf is white, so thinnest:
a hollow 2.2 mm deep in the plate, which glows brightest when you hold it up to a window. The 0.8 and 3.0 mm are **typical** figures for white PLA; they are not yet checked with a print.
Plastic does not dim light in a straight line, so the middle greys may come out lighter or darker than the picture.

## 4. Read the checks

The sketch checks three parts against a Prusa MINI+, a small printer whose figures funground knows:

**Predict.** The coaster, the window, and a window made thinner (`thinnest=0.4`) so more light gets through.
Which fail, and on which line?

**Answer.**

```
4. coaster: ok
4. window: ok
4. thinner window: thin walls: PROBLEM
```

The thinner window's full check says *the thinnest is about 0.4 mm … Thicken them, or they print weak or not at
all*. The limit is two widths of a 0.4 mm nozzle, 0.8 mm: the slicer can lay two lines side by side, which hold
together. That is why `lithophane` starts at 0.8 mm. The printer's figures (a 180 mm bed, a 280 °C nozzle) are
marked in the check as **typical for this printer, not yet checked: check yours**.

## 5. Into the slicer

```py
solid.save([pressed, window], "leaf_set.3mf", color=["forestgreen", "ivory"], names=["coaster", "window"])
```

**Predict.** Will the slicer see one object or two? Where will they sit?

**Answer.** `5. saved leaf_set.3mf: the coaster and the window, apart`. Two objects, named *coaster* and *window*,
each in its own colour, each where the sketch put it: the window was moved 50 mm across first, so they do not
overlap. In the slicer you can set each one apart. [Into the slicer](../slicer.md) has the three settings that
matter; for this set:

| Part | Layer height | Infill | Why |
|---|---|---|---|
| coaster | 0.2 mm | 15% | Pressed 1 mm: five layers show the leaf clearly |
| window | 0.12 mm | 100% | Fine steps between greys, and only thickness, not infill, decides the light |

The window is saved lying flat, as it prints. White or natural PLA lets the most light through.

## In short

- An SVG in millimetres comes in at its true size; predict the size from its numbers, then measure.
- A prediction from a formula and a measurement differ when curves become straight lines: say why, not just how much.
- `stamp` presses, raises or cuts through; `lithophane` makes light thin and dark thick, from 0.8 to 3.0 mm.
- The checks say which figures are typical and not yet checked; a test print is the final word.
