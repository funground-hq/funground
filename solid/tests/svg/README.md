# SVG files from drawing programs (FS-S-014, card SOL-25)

Each file holds the same drawing: an 80 x 30 mm plate at (10, 10) mm with a 10 mm hole at (30, 25) mm, on a
100 x 50 mm page. `solid/tests/test_solid_svg.py` reads each one with `solid.svg_shape()` and checks that it comes
out at exactly that size, with its hole.

Two files were made by the program itself. The others were written by hand in the program's own export habits:
its root attributes (units, viewBox), generator comment, styles and how it writes holes. None of those programs
can run on the machine that made this folder. A file exported by the real program is welcome in their place.

| File | Made by | What it tests |
|---|---|---|
| `funground.svg` | funground's own `f.save()` (the script in the test file's docstring) | width in pixels with no unit; a white background drawn first |
| `matplotlib.svg` | matplotlib 3.11 (`savefig`, size 100 x 50 mm) | width in points; a white background patch; a hole as a reversed sub-path |
| `inkscape_1x_mm.svg` | by hand, as Inkscape 1.x | width in mm and user units in mm; a layer with a translate |
| `inkscape_091_90dpi.svg` | by hand, as Inkscape 0.91 | width in mm, user units in pixels at 90 to the inch; even-odd in a style |
| `illustrator_points.svg` | by hand, as Adobe Illustrator ("responsive") | no width: a viewBox in points, 72 to the inch; class styles |
| `illustrator_px_knockout.svg` | by hand, as Adobe Illustrator | width in "px" that are points; a polygon; the hole as a white circle on top |
| `figma.svg` | by hand, as Figma | width with no unit (CSS pixels); `fill="none"` on the root; even-odd path |
| `sketch.svg` | by hand, as Sketch | width in px; nested groups with a translate; a light grey fill |
| `libreoffice_draw.svg` | by hand, as LibreOffice Draw | width in mm, user units of 1/100 mm; a white page rectangle first |
| `coreldraw_inches.svg` | by hand, as CorelDRAW | width in inches, user units of 1/1000 inch; class styles in CDATA |
| `laser_outlines.svg` | by hand, a laser-cutting file | outlines only, no fill: the inner outline is a hole |
