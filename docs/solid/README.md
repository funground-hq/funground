# Solids: make 3D objects in code, see them, print them

> **Not yet released.** The `solid` library is the package funground-solid (epic E-60, ADR-009, D-224). Its names
> follow D-222, the maintainer's choice of the solid library's names, 17 Dec 2026. Still provisional: `printers`, `printer`, `check` and `save(printer=)`, which D-222 did not cover, and the names added since.

With `from funground import solid` (install it with `python -m pip install funground-solid`, a separate package as
funground-ml is) you build objects for a 3D printer: blocks, cylinders, spheres, shapes lifted
from a drawing, letters, profiles spun on a wheel. You join them, cut holes with them and keep only where they
overlap. Then you look at the result on the canvas and save a file that a slicer opens.

![Four steps of a name tag: a plate, a hole, letters, the finished picture](images/learn_steps.png)

```py
import funground as f
from funground import solid

f.text_size(12)
f.text_align("center", "center")
tag = (solid.box(50, 22, 3).translate(-25, -11, 0)
       - solid.cylinder(5, 6).translate(-20, 0, -1)
       + solid.extrude(f.text_path("Asha", 0, 0), 2).translate(0, 0, 3))
tag.save("tag.3mf")                                           # open this in your slicer
f.size(500, 400)
f.image(solid.render(tag, 500, 400, color="darkorange"), 0, 0)
f.show()
```

## Pick your page

| You are | Start with | What it covers |
|---|---|---|
| **Learning to code** | [Your first printed object](learners.md) | Blocks, holes and letters; looking at it; saving and printing it |
| **Learning step by step** | [The ladder: one cup, three rungs](ladder/README.md) | 30 minutes: change one number; 3 hours: predict, measure, explain; 3 days: design it, drop it in physics, print it |
| **From a drawing to a print** | [From a shape to a print](shape_to_print/README.md) | 30 minutes: draw, lift, check, lay flat, save a key tag; 3 hours: an SVG at true size, a stamp, a lithophane, the checks, the slicer; 3 days: a phone stand in parts that fit |
| **A designer** | [Forms, patterns and pictures](designers.md) | Profiles, twists, patterns from noise, the three picture styles, light, colour and product shots |
| **An architect** | [Models at scale](architects.md) | Scale, massing from a table, plans, elevations and sections, sun studies, site models to print |
| **A developer** | [How it works](developers.md) | The solid tree, the geometry engine, the two renderers, files, the browser build, tests, limits |

## What it can do

| Make | See | Save |
|---|---|---|
| `box`, `cylinder` (and cones), `sphere` | `solid.draw()`: quick, follows the mouse | `.save("name.3mf")`: millimetres, opens in every slicer; `color=` and `name=` go with it |
| `extrude`: a drawing or points lifted up, with twist and taper | `solid.render()`: a finished picture with a sun, shadows and smooth curves | `.save("name.stl")`: the older format; `.save("name.glb")`: to look at in a 3D viewer |
| `revolve`: a profile spun round an axis | three styles: `"shaded"`, `"clay"`, `"lines"` | `picture.save("name.png")`: the picture |
| `+` or `.join()`, `-` or `.cut()`, `&` or `.common()` | any view: `turn`, `tilt`, `perspective`, `sun` | `solid.save([a, b], "set.3mf", color=[...])`: several parts, each apart; `"set.glb"` takes them to Blender, and `solid.load("set.glb")` brings them back |
| `.translate`, `.rotate`, `.scale`, `.mirror()`, `.row()`, `.ring()`, `.centered()`, `.on_bed()`, `.size`, `.bounds()`, `.center`, `.volume`, `.is_printable()` | several solids, each in its colour | |

## The words

| Word | Meaning |
|---|---|
| **solid** | A closed 3D shape with an inside and an outside, which is what a printer can make. |
| **slicer** | The program (PrusaSlicer, Cura, Bambu Studio, OrcaSlicer) that cuts a 3D file into layers and tells the printer where to go. |
| **3MF, STL** | 3D file formats. 3MF says its unit is the millimetre; STL has no unit, so a slicer guesses. Prefer 3MF. |
| **GLB (glTF)** | The 3D format web pages, games and viewers read. It is for looking at, not for printing, and it carries parts to a 3D program such as Blender and back. |
| **mesh** | The surface of a solid as many small flat triangles: how every file and every picture of a solid is made. |
| **render** | To make a picture of a 3D object, working out the light and shadow on each pixel. |
| **watertight, printable** | A mesh with no gaps or loose faces, so its inside is clear. `is_printable()` checks it. |
| **orthographic, perspective** | Two kinds of view. Orthographic keeps parallel lines parallel, as a technical drawing does; perspective makes far things smaller, as a camera does. |

## Where things are

- In the slicer, the three settings that matter: [slicer.md](slicer.md).
- The examples: [`examples/make/solid/`](../../examples/make/solid/). Each runs as printed and saves its 3MF and a picture.
- The decision and its reasons: ADR-009 (printable solids, accepted 15 Dec) and D-220, in the maintainer's records.
- The pictures on these pages are made by `tools/make_solid_images.py`, never drawn by hand.
