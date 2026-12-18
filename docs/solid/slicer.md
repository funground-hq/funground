# Into the slicer: the three settings that matter

> **Not yet released.** The names follow D-222, the maintainer's choice of the solid library's names, 17 Dec 2026; still provisional: `printers`, `printer`, `check` and `save(printer=)`, which D-222 did not cover.

A *slicer* is the program that cuts a solid into layers and writes the printer's instructions (G-code). funground
saves a 3MF file, and the slicer does the rest. This page is what to do there.

## Save it

```py
part.save("bracket.3mf")                                    # one solid
part.save("bracket.3mf", color="tomato", name="bracket")   # with a colour and a name the slicer can show
solid.save([box, lid], "box_and_lid.3mf", color=["cornflowerblue", "gold"], names=["box", "lid"])
```

A 3MF says its unit is the millimetre, so the part arrives at its true size. Several solids saved together stay
separate *objects*, each where you built it, with its own name and colour. On a printer with several filaments,
you choose a filament for each object in the slicer; the colour in the file is a label, not a choice of filament.

## Open it

Open the file in your slicer (PrusaSlicer, Bambu Studio, OrcaSlicer, Cura). The part sits on the bed the way you
built it: z is up in funground and in the slicer. If `solid.check()` said supports are needed, try `part.lay_flat()`
first. It may find a side that needs none.

## The three settings that matter

| Setting | Start with | Change it when |
|---|---|---|
| **Layer height** | 0.2 mm | Finer detail, such as stamped letters under 1 mm deep, a relief or a lithophane: 0.12 mm. A quick test piece: 0.28 mm. |
| **Walls and infill** | 2 or 3 walls, 15% infill | A part that takes a load: 4 walls, 25 to 40%. A lithophane: 100% infill, so that only thickness decides how much light gets through. |
| **Supports** | Off | `solid.check()` says supports are needed and `.lay_flat()` does not help: turn on "supports on build plate only" first. |

Everything else can stay as the slicer's profile for your printer and filament sets it. That profile already knows
your nozzle, temperatures and speeds.

## What was tested, and what was not

- **Tested:** the command-line programs of two free slicers, **PrusaSlicer 2.7.2** and **Slic3r 1.3.0** (from
  Ubuntu 24.04). Each read funground's 3MF with each object apart and at its true size. A cone sliced by each came
  out 29 mm wide at its second layer (its 30 mm base, less one line's width) and 3.6 mm wide at the top (its 4 mm
  tip), 30 mm tall: the right way up. The 3MF Consortium's own library, lib3mf 2.5.0, read the file in strict mode
  with no warnings, with each object's name and colour. `solid/tests/test_solid_slicers.py` repeats the slicer checks
  wherever those slicers are installed.
- **Not tested:** the slicers' windows. Whether each one *shows* the colour in the file is not checked, nor are
  Bambu Studio, OrcaSlicer and Cura. Nothing has been printed.
