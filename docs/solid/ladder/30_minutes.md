# 30 minutes: a cup that is yours

> **Not yet released.** The names follow D-222, the maintainer's choice of the solid library's names, 17 Dec 2026. [All three rungs](README.md).

You will run a sketch that makes a cup, change one number, and say what that number does.

## 1. Run it

Install the solid library once (`python -m pip install funground-solid`), then run
[`examples/make/solid/cup_spark.py`](../../../examples/make/solid/cup_spark.py). A cup appears. Move the mouse left
and right to turn it. Under it, and in the terminal, the sketch prints:

```
holds 222 ml · 64 g of PLA if printed solid · printable: True
· weight (typical): PLA at 1.24 g/cm³, 100% solid; a print with infill weighs less
· holds: filled to the brim, inside the flat-sided wall the computer makes (see 3_hours.md)
```

The two lines starting with · say what the numbers assume. The weight is **typical**: worked out from a usual
density for PLA, not weighed. The capacity is a **model** of the space inside. Neither is wrong, but each could
differ from a real cup, and these lines say how. The [3-hour](3_hours.md) and [3-day](3_days.md) rungs test both.

- **holds**: how much drink fits inside, in millilitres. The sketch measures the space inside the wall.
- **g of PLA**: how heavy the cup would be in PLA, the usual printing plastic, if it were printed with no air
  inside. A slicer usually leaves air inside thick parts, so a real print is often lighter.
- **printable**: whether the shape is one closed object, which is what a printer needs.

## 2. How the cup is made

The cup is half an outline, spun round the middle like clay on a potter's wheel (`solid.revolve`). The outline is
six corners, each a (radius, height) pair in millimetres, worked out from five numbers at the top:

| Number | Means |
|---|---|
| `HEIGHT = 80` | how tall the cup is |
| `RADIUS = 30` | how far the outside is from the middle, at the bottom |
| `FLARE = 6` | how much wider the top is than the bottom |
| `WALL = 2.5` | how thick the side is |
| `FLOOR = 4` | how thick the bottom is |

## 3. Change one number

Pick **one** number, guess what will happen to both readings, change it, run again.

| Change | holds | g of PLA |
|---|---|---|
| `WALL = 4` | less: the wall eats into the inside | more: there is more wall |
| `HEIGHT = 120` | more | more |
| `FLARE = 0` (straight sides) | less | less |

These three are checked every time the tests run, so they are true for the sketch as it is.

## You have done it when

You can say, for one number you changed: what you changed, what happened to **holds** and to **g of PLA**, and
why. For example: "I made `WALL` 4 mm. The cup holds 201 ml instead of 222, because the wall takes up room inside, and it is
90 g instead of 64, because there is more plastic."

## Words

| Word | Means |
|---|---|
| **profile** | the outline of half the object, cut down the middle |
| **revolve** | spin a profile round the middle to make a round object |
| **PLA** | the plastic most 3D printers use; 1 cm³ weighs about 1.24 g |
| **millilitre (ml)** | the same as one cubic centimetre (cm³), 1,000 mm³ |

Next: [3 hours, predict and measure](3_hours.md).
