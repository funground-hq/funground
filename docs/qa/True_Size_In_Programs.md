# Files at true size in real programs

FS-S-020, card FAB-3: "one file of each kind opened and measured". Each file was made as a learner makes it, opened
in a free program a learner, a makerspace or a print shop would use, and measured by that program.
`tests/test_true_size_in_programs.py` repeats every measurement wherever the programs are installed. CI does not
install them, so there it skips.

Measured on 16 Dec 2026, Ubuntu 24.04, from Ubuntu's packages.

| Kind | File | Program (version) | Drawn | Measured there |
|---|---|---|---|---|
| Slicer | `.3mf` from `part.save()` | PrusaSlicer 2.7.2, `--info` | 40 × 20 × 25 mm | 40.000 × 20.000 × 25.000 mm |
| Slicer | `.stl` from `part.save()` | PrusaSlicer 2.7.2, `--info` | 40 × 20 × 25 mm | 40.000 × 20.000 × 25.000 mm |
| Slicer | `.3mf` and `.stl` | Slic3r 1.3.0, `--info` | 40 × 20 × 25 mm | 40.000 × 20.000 × 25.000 mm |
| Cutter | `.dxf` from `f.save()` | Inkscape 1.2.2: its DXF importer, then `--query-all` | a 100 × 50 mm rectangle (red), a circle 20 mm across (blue) | 100.000 × 50.000 mm and 20.000 × 20.000 mm, with either "Read from file" or the default "Manual scale 1.0" |
| Print shop | `.pdf` from `f.save(bleed=f.mm(3), marks=True)`, `size("A4")` | Poppler 24.02 `pdfinfo -box` | an A4 page, 3 mm bleed | TrimBox 595 × 842 pt (209.9 × 297.0 mm); bleed 3.0 mm on each side |
| Print shop | `.pdf`, a black 100 mm square | Ghostscript 10.02.1, bounding box | 100 × 100 mm | 100.006 × 100.006 mm |
| Print shop | the same, rasterised at 600 dpi to the TrimBox, as a RIP does | Ghostscript 10.02.1 | 100 mm | 100.03 mm (one pixel is 0.042 mm) |

## What the numbers say

- **Every file arrives at true size.** 3MF says millimetres; STL has no unit, and both slicers read it as millimetres,
  as is the custom. The DXF says millimetres (`$INSUNITS` 4, `$MEASUREMENT` 1).
- **Inkscape draws an imported line 1 px wide** (0.2646 mm), and its measurements include that line, so it shows
  100.265 mm for the 100 mm rectangle. The test takes the line's width off.
- **A4 is 595 × 842 whole points** in funground (`page_size("A4")`), 0.1 mm narrower than A4's 595.28 points.
  That is well inside a print shop's cutting tolerance, but it is not exact.

## What was not tested

- **Inkscape opened directly on a DXF** waits for its import-options dialog, even from the command line. So the test
  runs Inkscape's own importer (`dxf_input.py`, the code that dialog runs) and has Inkscape measure the result.
- **A laser cutter's own program** (LightBurn, RDWorks) and **LibreCAD**: LightBurn and RDWorks are not free to
  run here, and LibreCAD's package would not install. A real box was cut from funground's DXF on 4 Dec (S-346, S-409),
  before this record.
- **A real print shop.** Poppler and Ghostscript are free PDF engines of the kind much print software is built on,
  but no shop has printed one of these files.
- **A slicer's window**, and Cura, Bambu Studio and OrcaSlicer.
