# From a shape to a print

> **Not yet released.** The `solid` names follow D-222, the maintainer's choice of the solid library's names, 17 Dec 2026: round solids take a diameter,
> `cylinder(height, diameter)`, and solids move with `translate` and `rotate`. Names added after D-222 are still
> provisional: `printers`, `printer`, `check` and `save(printer=)`, which D-222 did not cover, and `lay_flat`, `stamp`, `lithophane`, `relief`, `svg_shape`, `sketch_shape`, `text_shape` and `solid.save([...])`.

Three paths from a flat drawing to a file a slicer opens. Each has its examples, and a test runs them and checks
that they still print what the page says.

| Time | Page | You make | You learn |
|---|---|---|---|
| 30 minutes | [Draw it, lift it, print it](30_minutes.md) | a cloud-shaped key tag | the five steps every print takes: draw, lift, check, lay flat, save |
| 3 hours | [A leaf from another program](3_hours.md) | a coaster with a leaf pressed in, and a leaf that glows | true size from an SVG, stamps, lithophanes, reading the checks, the slicer |
| 3 days | [A phone stand in parts that fit](3_days.md) | a phone stand in four parts, and a fit test | design from real numbers, clearance, testing fit on the computer and on the printer, weighing |
| 3 weeks | [Outline only: a desk display in a case](3_weeks_outline.md) | (a design note, no code yet) an Uno and a 16×2 display in a printed case | proposed with the circuits lane; lists what must exist first |

```
 draw a shape ──► lift it ──► check it ──► lay it flat ──► save a .3mf ──► slicer ──► printer
  f.path()        extrude      check        lay_flat        save            (outside funground)
  svg_shape       stamp
  sketch_shape    lithophane
  text_shape
```

## The words

| Word | Meaning |
|---|---|
| **extrude** | To lift a flat shape straight up into a solid, as a biscuit cutter does to dough. |
| **overhang** | A face that leans out over nothing. Past about 45° from upright, a printer needs supports under it. |
| **supports** | Throw-away scaffolding the slicer adds under overhangs, broken off after printing. |
| **3MF** | A 3D file that says its unit is the millimetre, and keeps each part's name and colour. |
| **slicer** | The program (PrusaSlicer, Cura, Bambu Studio, OrcaSlicer) that cuts a 3D file into layers for the printer. |
| **typical** | A figure from a usual printer or plastic, not from yours. The checks say which figures are typical. |

Both pages end at the slicer. [Into the slicer](../slicer.md) covers the three settings that matter.
