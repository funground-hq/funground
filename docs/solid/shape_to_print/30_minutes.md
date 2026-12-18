# 30 minutes: draw it, lift it, print it

> **Not yet released.** The `solid` names follow D-222, the maintainer's choice of the solid library's names, 17 Dec 2026. [Both paths](README.md).

You will run one sketch that turns a drawing into a key tag, read what its checks say, and change two numbers.
Every print you make takes the same five steps.

![A sky-blue cloud drawn flat on the left, and the solid tag it makes on the right](../images/cloud_tag.png)

## 1. Run it

Install the solid library once (`python -m pip install funground-solid`), then run
[`examples/make/solid/cloud_tag.py`](../../../examples/make/solid/cloud_tag.py). It shows the drawing on the left
and the tag on the right, and saves `cloud_tag.3mf` beside it.

## 2. The five steps

**Draw a shape.** Its numbers are millimetres. Three circles and a rounded bar make a cloud, and a smaller circle
cut out of it makes the hole for a key ring:

```py
cloud = (f.path().circle(20, 30, 28)
         .union(f.path().circle(38, 22, 34))
         .union(f.path().circle(56, 30, 26))
         .union(f.path().rect(14, 28, 50, 16, 8))
         .difference(f.path().circle(14, 32, HOLE)))
```

**Lift it.** `solid.extrude(cloud, THICK)` lifts the drawing 4 mm up. The sketch then stands it up with
`.rotate(x=90)`, as you might stand a sign, so that you can see what the check makes of a bad way to print it.

**Check it.** `solid.check(standing)` reads the tag the way a printer would. It prints:

```
size: [63.0, 4.0, 39.0] mm, printable: True
on a typical printer, in PLA:
  ok          fits the bed: 63 x 4 x 39 mm on a 220 x 220 x 250 mm bed
  ok          no wall thinner than 0.8 mm (two widths of a 0.4 mm nozzle), ...
  PROBLEM     110 mm² of faces lean out more than 45° past upright, up to 88°, between 0 and 15 mm up: they need
              supports, unless the slicer can bridge them. On another side it needs none: .lay_flat() turns it
  ok          a typical printer's nozzle reaches 260 °C (funground's default); PLA prints at 190 to 220 °C ...
  not checked how the slicer fills it, bridges, and whether the first layer sticks: the slicer's preview shows these
```

*printable: True* says only that the tag is one closed solid. The check says more: standing up, the cloud's round
lower bumps lean out over nothing, and a printer would need supports under them.

**Lay it flat.** The check names its own fix. `standing.lay_flat()` turns the tag onto its largest flat face, and
the check of `flat` says `ok` on every line, with *it prints without supports*. The tag lies on its back, so it
looks mirrored in the picture. Either face works: the two are the same shape.

**Save it.** `flat.save("cloud_tag.3mf", color="skyblue", name="cloud tag")`. A 3MF says its unit is the
millimetre, so the slicer shows a 63 × 39 × 4 mm tag. Open it, and see [Into the slicer](../slicer.md).

## 3. Change two numbers

| Change | Predict first | What happens |
|---|---|---|
| `THICK = 4` to `THICK = 0.6` | Will it still pass? | The laid-flat tag's thin-wall line says PROBLEM: *the thinnest is about 0.6 mm*, under the 0.8 mm limit |
| `HOLE = 6` to `HOLE = 16` | Where does the hole end? | It reaches past the cloud's edge and opens it, so a key ring slips out. 14 mm still fits inside |

The 0.8 mm, the 45° and the 220 × 220 × 250 mm bed are **typical** figures, for a usual printer with a 0.4 mm
nozzle. They are not yet checked against a real print. Your printer may do better or worse; its maker's figures,
and a test print, say which.

## In short

- Draw, lift, check, lay flat, save: five steps for every print.
- `is_printable()` says the shape is closed; `check()` says whether a printer can make it, and how to fix it.
- The checks' figures are typical, not yet checked; a 3MF keeps your millimetres.
