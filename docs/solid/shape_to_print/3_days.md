# 3 days: a phone stand in parts that fit

> **Not yet released.** The `solid` names follow D-222, the maintainer's choice of the solid library's names, 17 Dec 2026. [All three paths](README.md). Do the [30-minute](30_minutes.md) and [3-hour](3_hours.md)
> pages first: this one uses their steps.

You will design a phone stand from your phone's numbers, make it in four parts that slot together, test what gap
your printer needs between a tab and its slot, then print the stand and put it together. One print can be a
single piece. A thing in parts has to *fit*, and fit is something you predict, test and then adjust.

![Left: the stand put together, a grey phone leaning in it. Right: its four parts lying flat, as they print](../images/phone_stand.png)

The worked answers are [`examples/make/solid/phone_stand.py`](../../../examples/make/solid/phone_stand.py) and
[`examples/make/solid/fit_test.py`](../../../examples/make/solid/fit_test.py). A test runs both, so the answers
below stay true.

| Day | You make | You predict | You test it with |
|---|---|---|---|
| 1 Design | a cheek, drawn from your phone's numbers | how wide the ledge must be | a model phone: does it go into the stand? |
| 2 Fit | two bars with tabs, and slots in the cheeks | how much plastic would clash with no gap | the parts' overlap, measured |
| 3 Print | a fit test, then all four parts | which gap your printer needs; the weight | a printed fit test, and a kitchen scale |

```
   cheek (×2)          bar (×2)                    put together
   ┌──╲                ┌─┬────────────┬─┐          cheek ▐▬▬▬▬▬▬▬▬▬▬▌ cheek
   │ ▭  ╲              │ │   middle   │ │            tab ┘ in a slot └ tab
   │   ▭  ╲            └─┴────────────┴─┘
   └────────           tab            tab
```

## Day 1: a cheek from your phone's numbers

Measure your phone's thickness in its case and put it in `PHONE` (9 mm in the example). `LEAN` is how far back it
leans from the table: 65°.

The cheek is a list of points, y counting up, lifted 4 mm with `solid.extrude`. The phone stands on a ledge, its
back against an edge that leans at `LEAN`. A lip in front stops it sliding off.

**Predict.** The phone is 9 mm thick. How wide must the ledge be: more than 9 mm, or less?

**Answer.** Less. Leaning, the phone's bottom edge tilts up, so it covers only `PHONE × sin(LEAN)` of the
ledge: 9 × sin 65° = 8.16 mm. The example adds 2 mm so the phone goes in easily:

```
1. the ledge is 10.16 mm wide; the back's top is 73.4 mm up
1. the phone goes 0.0 mm³ into the stand
```

The second line is the test. The sketch makes a model phone, a box 9 mm thick, 150 mm tall and 75 mm wide, leaning
with its back on the leaning edge and its bottom on the ledge. `(phone & stand).volume` is how much of it is
inside the stand: none, so it fits. **Try** a ledge 1 mm narrower than the phone's bottom edge
(`PHONE * math.sin(lean) - 1`): the phone's front corner goes 10.4 mm³ into the lip. A ledge of 9 mm plus the 2 mm
would fit too, only a little looser.

## Day 2: parts that fit together

The two cheeks are joined by two bars. Each bar has a **tab** at each end, 6 × 4 mm, that goes through a **slot**
in a cheek. The bar's middle is wider than its tabs, so it stops at the cheek: that holds the cheeks 60 mm apart.

A printer squeezes plastic out a little wider than the line it is told to draw. A slot printed exactly as big as
its tab is too tight. So each slot is bigger than its tab by a **clearance**, `CLEARANCE` (0.2 mm), on every
side: 6.4 × 4.4 mm.

**Predict.** If the slots were 0.2 mm *smaller* than the tabs on each side (5.6 × 3.6 mm), how much plastic would
clash? There are 4 tabs, each through a cheek 4 mm thick. (The shapes are all rectangles, so the answer is exact.)

**Answer.**

```
2. with 0.2 mm clearance the tabs and slots overlap by 0.0 mm³
2. with -0.2 mm (slots smaller than tabs) they overlap by 61.44 mm³
```

Each tab is 6 × 4 = 24 mm² across; each tight slot is 5.6 × 3.6 = 20.16 mm². The difference is 3.84 mm², through
4 mm of cheek: 15.36 mm³ for each tab. Four tabs: **61.44 mm³**. The sketch measures the same, with
`(bar & cheeks).volume`. A design you can test on the computer can tell you two parts clash before you print them.

How the bar is made is worth a look: `bar()` builds it **lying flat**, as it prints, with its tabs' top flush with
its middle's top. Printed upside down on that face, nothing hangs in the air. `across_the_stand()` turns that same
bar to go from cheek to cheek. One part, one definition, two places.

## Day 3: test the fit, then print

**First, the fit test.** 0.2 mm is a **typical** clearance for a 0.4 mm nozzle, not yet checked on your printer.
Print [`fit_test.py`](../../../examples/make/solid/fit_test.py)'s plate and key:

![A coral plate with four slots, one corner cut off, and a blue key with a tab on its end](../images/fit_test.png)

```
slot 1: 6.2 x 4.2 mm, a gap of 0.1 mm each side
slot 2: 6.4 x 4.4 mm, a gap of 0.2 mm each side
slot 3: 6.6 x 4.6 mm, a gap of 0.3 mm each side
slot 4: 6.8 x 4.8 mm, a gap of 0.4 mm each side
plate: ok
key: ok
```

Slot 1 is at the cut corner. Push the key's tab into each slot. Write down, for each, *will not go*, *firm*, or
*loose*. The smallest gap that is firm is your clearance. Put it in `CLEARANCE` in `phone_stand.py`.

**Then the stand.** The sketch checks each part as it will print, and saves all four in one file:

```
3. cheek 1: [70.0, 73.4, 4.0] mm, ok
3. cheek 2: [70.0, 73.4, 4.0] mm, ok
3. bar 1: [68.0, 10.0, 6.0] mm, ok
3. bar 2: [68.0, 10.0, 6.0] mm, ok
3. all four: 32 g of PLA if printed solid (1.24 g/cm³, typical)
3. saved phone_stand.3mf: four parts, apart, flat on the bed
```

The four parts arrive in the slicer named and coloured, and lie 145 × 105 mm across the bed. Use the slicer's
usual settings ([Into the slicer](../slicer.md)): 0.2 mm layers, 2 walls, 15% infill.

**Predict, then weigh.** The sketch says 32 g if solid. A slicer fills the inside at 15%, so the print is lighter.
Before you print, write down how much lighter you think it will be. Then read the slicer's estimate, and weigh the
print on a kitchen scale. The 1.24 g/cm³ is a **typical** figure for PLA, not checked against your spool.

| What you write down | Predicted | Slicer says | Weighed |
|---|---|---|---|
| weight of the four parts | 32 g if solid; ___ g as printed | ___ g | ___ g |
| your clearance | 0.2 mm (typical) | | ___ mm, from the fit test |
| does the phone stand? | yes, 0.0 mm³ into the stand | | ___ |

## The names used here (D-222)

D-222 settled these on 17 Dec 2026: `translate` and `rotate` (they were `move` and `turn`), and round solids take a
diameter. `check` and `save([...])` came after D-222 and are still provisional; if they change, the examples and
these pages change with them, and the tests will say where.

| Used here | What it does |
|---|---|
| `solid.extrude`, `solid.box`, `.translate`, `.rotate` | make and place the parts |
| `&` and `.volume` | measure an overlap: how much of one part is inside another |
| `solid.check(part).problems` | the check's problem lines only |
| `solid.save([...], names=..., color=...)` | several parts in one file, each named and coloured |

## In short

- Design from real numbers: a phone leaning at 65° covers 9 × sin 65° = 8.16 mm of ledge, less than its thickness.
- Test fit on the computer first: `(a & b).volume` is 0 when parts fit, and the clash when they do not.
- A clearance of 0.2 mm is typical; a fit test tells you yours. Build each part lying as it prints.
