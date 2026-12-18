# 3 days: design it, drop it, print it

> **Not yet released.** The names follow D-222, the maintainer's choice of the solid library's names, 17 Dec 2026. The physics day needs funground-physics as well.
> [All three rungs](README.md).

You will design a cup of your own, predict how it behaves, test the prediction in a physics world, then print it
and weigh it. Two capabilities work together: the **solid library** makes the object and the file, and the
**physics library** shows how it stands, tips and holds things. At the end you can show a printed cup and a page
of your predictions next to what really happened.

| Day | Library | You make | You predict |
|---|---|---|---|
| 1 Design | solid | your cup's profile, and the cup it makes | its weight, and how far it can lean before it tips |
| 2 Drop | physics | the cup in a physics world, with a steel ball | whether it stands, tips, holds the ball |
| 3 Print | solid, then a slicer and a printer | the printed cup | its weight on a kitchen scale |

## Day 1: design it

Run [`examples/make/solid/cup_profile.py`](../../../examples/make/solid/cup_profile.py). The left half is a grid in
millimetres; its left edge is the middle of the cup. Click the corners of half a cup, cut down the middle: along
the bottom, up the outside, over the rim, down the inside and back to the middle. The right half shows the cup
your outline makes, spun round. Backspace takes the last corner away; c clears.

It starts with a cup already drawn, the one physics' example uses, and reports:

```
65 g of PLA if printed solid · leans 49° before it tips · printable: True
· weight (typical): PLA at 1.24 g/cm³, 100% solid; a print with infill weighs less
· lean (your prediction): a solid cup of one material, tipped on the edge of its base; day 2's physics world measures its own balance point from the mesh it is given
```

**Leans 49° before it tips.** Every object has a **balance point** (its *centre of mass*): it behaves as if all its
weight were there. Tilt the cup on the edge of its base, and it falls over once the balance point passes beyond
that edge. The sketch works the balance point out from your outline (its function `balance()` explains how), then
the angle from the base's radius and the balance point's height. A wider base, or a heavier floor, lets it lean
further: the same cup with a 40 mm base leans 61°.

**65 g is a typical estimate**, not a measurement: it assumes PLA weighs 1.24 g for every cubic centimetre, and that
the cup is printed completely solid. Both assumptions are printed under the readout; day 3 shows why the real print weighs less.

Make it yours: change the outline until you like it, and write down its weight and its lean. Press **s**: it saves
`cup_profile.3mf` and prints your `PROFILE`, a list of (radius, height) points.

**You have done day 1 when** you have your own `PROFILE`, its predicted weight and lean, and one sentence on why the
lean is what it is.

## Day 2: drop it

Open physics' [example 20, "Print and drop"](https://github.com/funground-hq/funground-physics/blob/main/examples/20_print_and_drop.py)
(install funground-physics as its page says). Replace its `PROFILE` line with yours and run it. Your cup stands in a
physics world with its real weight, worked out from the same solid. Press **b** to drop a steel ball into it; drag
the cup to tilt it.

First read what the physics world says about your cup: its mass, and where it puts the balance point. The physics
world works these out itself, from the mesh it is given and its own density, and it is the physics world that
decides whether the cup tips. Compare them with your day-1 numbers: if they differ, say why before you go on.

Test your predictions:

1. Does it stand on its own?
2. Does it hold the ball, or does the ball knock it over?
3. Tilt it slowly by dragging the rim. Roughly where does it go over? Compare with your lean.

The example prints how it models your cup, and you should read those lines too. Your cup **collides as boxes**
filling it, from a grid of small cubes, so a thin wall may let the ball through. It is **drawn with flat faces**,
said in millimetres, as on the [3-hour page](3_hours.md). The physics world, the picture and the printer each see a
slightly different cup, and each says how.

**You have done day 2 when** you have written, for each of the three questions, what you predicted and what
happened, and changed the design once because of it (a wider base, a thicker floor) with its new lean.

## Day 3: print it

1. Run your final design in `cup_profile.py`, check it says `printable: True`, and press **s**.
2. Open `cup_profile.3mf` in a slicer (PrusaSlicer, Cura, Bambu Studio, OrcaSlicer; all free). The file says its
   unit is the millimetre, so the size is right without asking.
3. Before printing, write down three weights:
   - the sketch's: "g of PLA if printed solid";
   - the slicer's estimate (it shows the filament it will use, in grams);
   - your guess of what the scale will say.
4. Print it, then weigh it on a kitchen scale.

The slicer's estimate and the scale will be **lighter** than the sketch's weight. The sketch weighs the cup as if
it were solid plastic. A slicer prints outer walls (*perimeters*) and fills the inside of thick parts with a sparse
pattern (*infill*), often 15 to 20 percent. A thin cup wall may be all perimeter, so a thin cup comes close to the
sketch's weight and a thick one does not. Your explanation should say which is true for your cup, with the slicer's
numbers.

**You have done day 3 when** you have the printed cup, the three weights and the scale's, and a sentence for each
difference.

## What you can show at the end

- your cup, printed;
- your outline (`PROFILE`) and a picture of it from `cup_profile.py`;
- a table: predicted and measured, for the weight (solid, slicer, scale) and for the lean (sketch, physics);
- one change you made because a prediction was wrong.

That table is the start of a portfolio piece: the 3-month rung is a project of your own taken into the physical
world in the same way.

## Words

| Word | Means |
|---|---|
| **balance point** (centre of mass) | the point where an object's weight acts as if it were all there |
| **lean** | how far an object can tilt on the edge of its base before its balance point passes the edge |
| **slicer** | the program that cuts a 3D file into layers and plans the printer's path |
| **perimeter** | the solid outer walls a slicer prints round every layer |
| **infill** | the sparse pattern a slicer prints inside thick parts to save plastic and time |
| **collides as boxes** | the physics world's stand-in for a hollow shape: small boxes that fill it, so things can fall inside |
