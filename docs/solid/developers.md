# How the solid library works

> **Not yet released** (E-60, ADR-009). The names follow D-222, the maintainer's choice of the solid library's names, 17 Dec 2026.

The library is a separate package, **funground-solid**, in the `solid/` folder of the funground repository, as
funground-ml is in `ml/` (D-224). The core holds only a stub, `funground/solid/__init__.py`, so that
`from funground import solid` works when funground-solid is installed and says "a separate install" when it is not.
The core never imports manifold3d or numpy.

```
github.com/funground-hq/funground
├─ funground/solid/__init__.py      the stub in the core
├─ solid/pyproject.toml             funground-solid: needs funground, manifold3d, numpy
├─ solid/funground_solid/           the library
└─ solid/tests/                     its tests (CI runs them after the core's, which run without it)
```

The library has four jobs: describe a solid, compute its geometry, show it, and save it. Each job lives in its own
module in `solid/funground_solid/`, and only one module touches each outside library.

```mermaid
flowchart LR
    U["learner code<br/>solid.box(...) - solid.cylinder(...)"] --> M["_model.py<br/>Solid: an immutable tree<br/>Box, Cylinder, Extrude, Join, Move ..."]
    M --> E["_engine.py<br/>the only manifold3d importer<br/>tree to mesh, cached"]
    E --> D["__init__.draw()<br/>painter's algorithm<br/>funground draw ops"]
    E --> R["_raster.py<br/>the only numpy importer<br/>depth buffer, shadow map"]
    E --> F["_files.py<br/>3MF and STL<br/>plain Python"]
    E --> X["_resource.py<br/>mesh_resource: metres, float32<br/>content key, approximations"]
    X --> D
    X --> R
    X --> G["_files.py: GLB<br/>for 3D viewers"]
    X --> W["a 3D scene, a physics world<br/>(the same key)"]
    E --> K["_checks.py<br/>check(): fits the bed, thin walls,<br/>overhangs, material<br/>ADR-P3 sentences"]
    K --> PR["_printers.py<br/>printers and materials by name"]
    D --> C["the canvas<br/>(Cairo, Canvas2D, PDF, SVG)"]
    R --> P["a Picture<br/>f.image(), .save('x.png')"]
    F --> S["the slicer"]
```

## The solid: a tree of plain data

`Solid` holds a node from `_model.py`: frozen dataclasses such as `Box(width, depth, height, center)`,
`Extrude(polygons, height, twist, top_scale)`, `Move(child, x, y, z)` and `Join(kind, children)`. Every
operation returns a new `Solid` around a new node; nothing is ever changed in place. That gives three things:

- **Learners can reuse parts.** `hole` is still the same hole after `plate - hole`.
- **Geometry is lazy and cached.** `_engine.manifold(solid)` builds the manifold3d object the first time it is
  needed and keeps it on the solid (`solid._mesh`). The tree is cheap to build, so a sketch can make one every frame.
- **The tree is printable as text** and comparable, which keeps tests simple.

Outlines go through `orient()` before they reach the engine: outer outlines counter-clockwise, holes clockwise,
decided by how deeply each is nested (the *even-odd* rule). manifold3d's `CrossSection` fills by the *positive*
rule, so without this a letter's counter would be filled in.

Drawn paths are flipped in y (the canvas counts y downward) so they read the same from above. Typed point lists
are not flipped: `(radius, height)` means what it says.

## The engine: manifold3d

[manifold3d](https://github.com/elalish/manifold) (Apache-2.0) does the booleans, extrusions and revolutions and
guarantees a *manifold* result: every edge shared by exactly two triangles, so the mesh is closed and a slicer can
tell inside from outside. `_engine.py` is the only module that imports it (`solid/tests/test_solid_boundaries.py`).
manifold3d is a dependency of funground-solid, so it is always there; if an install is broken, the message names
`pip install --force-reinstall funground-solid`.

- `batch_boolean` joins many solids in one step, which is much faster than a chain of pairs. This is why the
  examples cut all holes with one `-`.
- A twist is built in steps of at most 3 degrees, so a 90-degree twist is a real spiral, not one long slanted step.
- `arrays(solid)` hands the renderer numpy arrays straight from manifold3d, with no Python lists in between.

### When the engine gives no answer (FS-S-006)

manifold3d either raises `ManifoldError` while building (an infinite size) or builds a result carrying an error
status (a point moved by infinity or nan). `_engine.manifold()` is the one place every call goes through, and it
turns both into `EngineFailure`, a `FungroundError` with `kind = "engine failure"` and `status`, manifold3d's own
name for it (ADR-P3). The message names the status and guesses no cause: "manifold3d could not make this solid: it
reported NonFiniteVertex (Non-finite vertex). Nothing was made, so there is nothing to draw, measure or save."
`is_printable()` raises it rather than answering False, because the engine did not answer. An empty solid is not a
failure: the engine answered "nothing", and `save()` says the solid is empty.

The statuses a learner's solid can reach, found by trying: `InvalidConstruction`, `NonFiniteVertex` and
`ResultTooLarge` (`solid/tests/test_solid_engine_status.py`).

## The mesh for others: `mesh_resource` (FS-S-001)

A solid measures in millimetres, because slicers do. A 3D scene and a physics world measure in metres, z up
(physics FP-ADR-0002; core's scene model, Runtime_Architecture.md §5). `solid.mesh_resource(s)` is the one place
the two meet. It returns a `MeshResource`:

| Field | What it is |
|---|---|
| `key` | 16 hex digits: sha1 of the float32 vertices, then the int32 triangles. Physics computes the same key for the same mesh, so a renderer gets each mesh once |
| `vertices` | n x 3 float32, metres, z up |
| `triangles` | m x 3 int32, counter-clockwise seen from outside |
| `exact` | True when the mesh is the asked-for shape, apart from float32 rounding |
| `approximations` | one line each, worked out from the solid's tree: round sides as flat faces, sphere and revolve steps, twist steps, drawn curves as flat segments, the preview's simplification. Each line is an ADR-P3 assumption: `str(line)` is its sentence, sizes in mm; `line.values` holds every number the sentence shows (name, value, unit; millimetres also as `si` metres); `line.about` is `model`, or `view` for the preview; `line.label` is `simplified` |
| `rounding` | the most float32 moved any point, in mm (about 2e-6 mm for a 40 mm cup) |

It is made once and kept on the solid. `vertices, triangles = resource` unpacks it into the pair a physics world's
`mesh()` takes. `draw()` and `render()` read it too, so the pictures show the mesh a scene would get; the tests
check this, and that the mesh crosses physics' wire format v1 bit for bit.

**What is exact and what is close.** `is_printable()`, `volume` and the 3MF and STL files use the full float64
mesh: exact. The mesh itself approximates round things with flat faces; `approximations` says by how much.
A physics world keeps each line's values, label and `about` when it carries the mesh (funground-physics' honest
model). The line types (`_honest.py`) stand in for core's ADR-P3 module, with the same names and fields as
physics' stand-in; they are not public names. The .glb file stores the sentences only.
`draw()` also drops details under half a pixel, and `render()` shades faces meeting at under 35 degrees as one
smooth curve; neither changes the mesh.

## Two renderers

| | `solid.draw()` | `solid.render()` |
|---|---|---|
| Output | Filled triangles as funground draw ops | A `Picture` of pixels |
| Method | *Painter's algorithm*: sort triangles far to near, paint them in order | *Depth buffer*: keep the nearest surface for every pixel |
| Shading | Flat, one shade per triangle | Smooth corners, a sun, sky and fill light, shine |
| Shadows | None | Cast shadows and a floor shadow, from a *shadow map* |
| Where it draws | Any funground target: window, browser, PDF, SVG | Pixels, drawn on any target with `f.image()` |
| Use it for | Turning the object with the mouse | A finished picture |
| Several solids | A list, each in its colour; painted together far to near | A list, each in its colour |
| Where it can be wrong | Solids that pass through each other, and long thin triangles side by side, can show the far one in front: each triangle is sorted by its middle | Nowhere in the order: every pixel keeps the nearest surface |

`draw()` is the fallback for 3D where a device has no WebGL (Runtime_Architecture.md §7.1, test 7): it needs only
funground's 2D drawing.

`draw()` first merges away details smaller than half a pixel at the size it is drawn (manifold3d's `simplify`; one
mesh is kept per doubling of size). Then it splits long edges, to a tenth of the object's radius, so the
far-to-near sort has small triangles to sort. On the five hard models of S-454 it differed from a depth-buffered
picture on 0.00% of pixels. The projecting, shading and sorting run in numpy (`_raster.preview`). Shades are
rounded to 48 steps, and neighbours in painting order with one shade are painted as one path. Most of the time is
funground's drawing calls, about 20 µs a shape, so fewer shapes is what makes it faster. Simplifying took the vase
from 284 to 156 ms; the pictures differ on under 1% of the object's pixels, at its edges. Joining shades helps
little on boxy shapes, whose faces interleave in the painting order.

![The quick preview and the rendered picture of two linked rings](images/preview_vs_render.png)

### The render pipeline

`_raster.render()` works in numpy arrays from start to end; no Python loop runs once per triangle or per pixel.

1. **Camera.** A turn about z, then a tilt, as one 3x3 matrix. With `perspective`, points are divided by their
   distance from the eye; the picture is fitted to the object's projected bounds with a 7% margin.
2. **Rasterise** (`rasterise()`). Each triangle facing the camera is split into rows of pixels (*scanlines*), and
   only the pixels between its edges are tested. That makes a long thin triangle cost what it covers, not its whole
   bounding box. Corner weights are corrected for perspective. `np.minimum.at` keeps the nearest depth per pixel,
   and the samples that equal it win.
3. **Normals.** Each corner of each triangle gets the area-weighted mean of the face normals around its point,
   counting only faces within 35 degrees of its own (the *crease angle*). Curves look smooth and box edges stay
   sharp.
4. **Shadow map.** The same rasteriser, seen from the sun, 1024 x 1024, keeping only depth. It is fitted round the
   object and round the object's shadow on the floor. A point is in shadow when something nearer the sun covers it.
   Nine neighbouring looks are averaged, which softens the edge (*percentage-closer filtering*). Points step off
   the surface along their normal first, so a surface does not shadow itself in speckles (*shadow acne*).
5. **Shading.** Sky light (more from above), a weak fill light opposite the sun, the sun's light (dimmed by the
   shadow) and a highlight (Blinn-Phong, exponent 48). `clay` uses one warm white, `lines` uses white with no light.
6. **Floor.** For each empty pixel, a ray from the camera meets the plane under the lowest point. Where that point
   is in shadow, the pixel becomes see-through black. The floor shadow fades out between about 1.3 and 3.5 times the object's radius from its middle.
7. **Outlines.** Lines go where neighbouring pixels differ in coverage, jump in depth (more than 3% of the radius),
   turn more than the crease angle, or belong to different solids.
8. **Supersampling.** Everything runs at twice the size and every 2 x 2 block is averaged, which smooths the
   edges. Colour is kept multiplied by alpha (*premultiplied*), as Cairo stores it, so `Picture.from_pixels` takes
   the bytes as they are.

### How long it takes

The examples' models, 400 x 400 pixels (`draw()` at size 360), on the development container (Python 3.13, numpy 2), warm runs:

| Model | Triangles | `draw()` | `render()` shaded | clay | lines |
|---|---|---|---|---|---|
| Twisted vase | 23,396 | 156 ms | 727 ms | 764 ms | 226 ms |
| Noise coaster | 2,896 | 19 ms | 536 ms | 495 ms | 190 ms |
| Massing study | 1,114 | 75 ms | 519 ms | 509 ms | 152 ms |
| House section | 416 | 56 ms | about 800 ms | about 800 ms | 206 ms |

The time follows the pixels covered more than the triangles: the house has few triangles but large walls, and
the shadow map does not skip back faces. The first render of a session also pays numpy's start-up costs (1.7 s on
the house). In the browser, the Pyodide build of manifold3d ran its calls 8 to 10 times slower than native (S-449),
and numpy in Pyodide is slower again, so a render there is a few seconds: draw once, not every frame.

The quick preview's numeric work (the mesh once, then projecting, shading and sorting each frame) was timed in
Pyodide 314.0.7 under Node with `solid/tools/time_preview_pyodide.mjs` (FS-S-002), at size 400:

| Model | Triangles | First mesh | Each frame (median) | Native, each frame |
|---|---|---|---|---|
| Vase | 7,782 | 33 ms | 11 ms | 7 ms |
| Twisted box | 3,212 | 9 ms | 5 ms | 2 ms |
| Coaster | 1,986 | 12 ms | 3 ms | 1 ms |

Not in these numbers: the 2D drawing that turns the paths into pixels, which natively is most of `draw()`'s time.

## Files

`_files.py` writes all three formats in plain Python: no other library.

**Names and colours in the 3MF** (FS-S-018). `objects_xml` writes each solid as its own `<object>` and build
`<item>`, with no transform, so it stays where it was built. A colour goes in one `<basematerials>` group of the 3MF
core spec, with one `<base displaycolor="#RRGGBBFF">` for each coloured object, which points at it with `pid` and
`pindex`. That is the core spec's own colour, which any reader may use. Slicers keep filament choices in their own
config files, which funground does not write. The file's stem is its `Title` metadata. Several solids are refused
for STL (no objects, no colours). `solid.save([...])` and `part.save(color=, name=)` both call
`_files.save_parts`.

**Parts to a 3D program and back** (`_glb.py`). A `.glb` with several parts, or with a name or a colour, has one node
for each part. Its place is the part's outermost `translate`, `rotate` and `scale` calls (`placement()`), so the point
that was (0, 0, 0) when the part was made is the point Blender turns it about. The mesh is turned to y-up here, so no
odd rotation is left on the object. `solid.load()` reads a `.glb` from any program: it joins the points that exporters
repeat for shading, turns y-up metres into z-up millimetres, and keeps each part's place as Scale, Turn and Move
around a `Mesh` node. A surface that is not closed is an error that names the part. `same_shape()` tells a part that
was only moved, whose place can be written back as code, from one that was reshaped. Only data crosses: a script that
calls Blender's Python has to be under the GPL, so none is kept here.

**Thin walls** (`_engine.thin_spots`, FS-S-012). The solid is sliced every `step` mm along z, and along x and y by
turning it first. Each slice is opened, as image processing says: shrunk by half the limit with mitred corners,
then grown back. Pieces that do not come back (bigger than a twentieth of the limit squared, to ignore polygon
noise) are thinner than the limit. A piece counts only if a slice in another direction loses a piece whose box
overlaps it, which keeps out a ball's small top layers and a cone's tip. `narrowest` then halves the opening width
twelve times on up to twelve of the flagged slices to say how thin. Each direction gets 150 slices across the part, never
closer than 0.2 mm (a common layer height); something smaller than the spacing in two directions can slip between
slices, and the sentence says the widest spacing used when nothing is found.

**Lay it flat** (`_orient.py`, FS-S-015). The sides tried are the box's six directions and the 20 biggest flat
faces of the convex hull (`_engine.hull_arrays`), without repeats. For each, `down(n)` finds the `rotate(x, y, 0)`
that points it straight down; the mesh's points are turned by the same matrix (checked against the engine's
`rotate`) and measured as the overhang check measures them (`_orient.measure`, which `_checks._overhangs` now
uses too). Least overhang wins, within 1 mm² or 1%; then most area on the bed; then the lowest; then no turn at
all. A ball, which no side helps, stays as it is.

**Stamp** (`_stamp.py`, FS-S-016). Only joins and moves, so the engine does the geometry. Another side is the top
side with the solid turned first (`SIDES`: a turn that brings that side up, read as seen from in front of it) and
turned back after, last turn first. On the top, the drawing is extruded into a *column* through the whole solid,
its box's middle at the side's middle plus `at`. Raised adds `(body.translate(z=d) - body) & column`; pressed takes away
`(body - body.translate(z=-d)) & column`; through takes away the column. That is why a stamp follows a curved surface,
at a depth measured straight in, and why it marks every surface under it that faces that side. The result is a
`Stamp` node around the built tree, holding the solid before and the column, so `_resource` lists the stamp's two
lines (`_stamp.assumptions`) and the solid's and drawing's own once each, not the solid's three times.
`_engine.shadow_area` (the area seen straight down) compares the column's footprint with the part that met the
solid: below 99.5% it warns how much missed.

**Relief and lithophane** (`_relief.py`, FS-S-017). The picture is shrunk with core's `Picture.resize` to at most
one point per 0.2 mm (`FINEST`) and never more than its pixels. Each point's CIE L\* (from sRGB, over white) becomes
a thickness, and the grid goes into a `Heights` node (rows from the back, spacing, and its lines). The engine builds
it from `_raster.height_map_mesh`: a top through the points, a flat bottom and four sides, each triangle facing out,
made with numpy in `_raster` so that the boundary holds (numpy only there, manifold3d only in `_engine`).
manifold3d checks that the mesh is closed, as for any other node. A 320 x 200 picture is 64,000 points and about
255,000 triangles, made in well under a second.

**SVG at true size** (`_svg.py`, FS-S-014). Core's reader (`funground/svg.py`, unchanged) fits the viewBox into the
width and height and gives CSS pixels with every transform applied; `_svg` multiplies by 25.4/96 when the root's
width or height has a physical unit. Without one it reads the file's habit: 72 to the inch when an "Adobe
Illustrator" generator comment is in the first 2 KB, else 96, and warns. Shapes are painted in order with path
booleans: a fill adds unless all of red, green and blue are 242 or more (paper), which subtracts; closed outlines
with no fill are combined with xor, so nesting makes holes. The result is one `PathBuilder`, flipped by `extrude`
like any drawn path.

**Overhangs** (`_checks._overhangs`, FS-S-013). On the full float64 mesh, each triangle's normal is the cross product
of two edges. A face needs support when its normal points down by more than 45 degrees (`nz < -sin 45° x |n|`) and
it is not on the bed (all three corners within 0.01 mm of the lowest point). The arrays come from `_engine.arrays`
and are used through their own methods, so numpy is still imported only in `_raster.py`. Bridges are not told
apart: the sentence says "unless the slicer can bridge them".

- **3MF**: a zip with `3D/3dmodel.model` (XML, `unit="millimeter"`), `[Content_Types].xml` and `_rels/.rels`.
  The slicer gets the right size with no question asked.
- **STL**: binary, one normal and three corners per triangle. It has no unit; slicers assume millimetres.

- **GLB** (FS-S-004): binary glTF 2.0, for 3D viewers, web pages and game engines, not for printing. It holds the
  mesh resource's bytes exactly (metres, float32), with no normals, so a viewer shades the flat faces that would
  print. glTF counts y as up, so its one node carries a quarter turn about x; the mesh's `extras` carry its key,
  units and approximations. The Khronos glTF validator gave a vase 0 errors, 0 warnings.

All three refuse an empty solid. 3MF and STL are read back in the tests, where the volume is worked out again from
the file's triangles; GLB is read back by the spec's layout and compared with the mesh resource byte for byte.

## In the browser

[funground-manifold-wasm](https://github.com/funground-hq/funground-manifold-wasm) builds manifold3d for Pyodide
(WebAssembly) with funground-cairo-wasm's toolchain. It needs one patch: no threads, the Python bindings turned on
under Emscripten, one narrowing cast and no stub generation. The wheel is byte-reproducible (`SOURCE_DATE_EPOCH`),
and a Node smoke test checks the same numbers as the native wheel. numpy is part of Pyodide. Story S-451 puts the
wheel into funground-web's runtime.

## Tests

| File | What it checks |
|---|---|
| `solid/tests/test_solid.py` | Sizes and volumes; holes; booleans; immutability; extrude with holes and text; revolve; y direction of points and paths; bad values; STL and 3MF read back; the preview's ops; the missing-engine message |
| `solid/tests/test_solid_render.py` | The rasteriser on hand-made triangles (no gaps, nearer wins, back faces skipped); picture size; colour and transparency; background; occlusion between solids; the shadow; the lines style; the same bytes every time; errors |
| `tests/test_solid_examples.py` (core, skipped without funground-solid) | Every sketch in `examples/make/solid/` runs as printed and saves its files, and none says `printable: False` |
| `solid/tests/test_solid_checks.py` | Printers by name and your own by numbers; each check's outcome shown by a solid that gives it (fits, fits turned, too big, too tall); materials (closed case, nozzle too cool, temperature unknown); checks not built yet stay unknown; every number in every sentence is in its values (ADR-P3 §4); save(printer=) warns and still saves |
| `solid/tests/test_solid_thin_walls.py` | Thin walls: a thin cup wall, a thin floor, a fin and a pin each fail; a box, a ball, a cone and a 2 mm cup pass; the thinnest wall and where it is; the limit follows the nozzle; the twisted vase example keeps its wall |
| `solid/tests/test_solid_overhangs.py` | Overhangs: a T's flat ceiling, a ball's underside and a wide cone on its point each fail; a box, a cone on its base, a narrow cone on its point, a 45° step and the T upside down pass; how much, how steep and where |
| `solid/tests/test_solid_svg.py` | SVG files from eleven drawing programs' habits (`solid/tests/svg/README.md`: two made by the program, nine by hand): each at its true size and with its hole; pixel files warn, others do not; Illustrator's points; `width=`; a white background is paper; y reads from above |
| `solid/tests/test_solid_lay_flat.py` | Lay it flat: a T, a wide cone on its point, an L bracket and a mushroom each need supports as they stand and none laid flat, with their volume kept and on the bed; a box lies on its biggest face; a ball stays as it is and check says supports needed; the turn matches the engine's |
| `solid/tests/test_solid_stamp.py` | Stamp: raised, pressed and through by depth; on each of six sides the drawing reads as seen from that side (a mark shows which way round); `at=`; on a ball the stamp follows the surface; text and an SVG; a drawing past the edge warns how much; a cup's inner floor is marked, as its line says; the lines are traceable and the solid's own kept; mistakes said plainly |
| `solid/tests/test_solid_relief.py` | Relief and lithophane: lightness from black to white as the eye sees it; a plate of one colour has the thickness the rule gives; lighter is higher (relief) or thinner (lithophane), and the picture's top is at the back; size from the width and the picture's proportions; points no finer than the pixels or 0.2 mm; a file by name; the lines are traceable, the light model is labelled simplified and the range typical and not printed; it joins and passes the print checks; mistakes |
| `solid/tests/test_solid_3mf.py` | The 3MF: several solids as separate objects with names and `basematerials` colours (`pid`, `pindex`), each where it was built, nothing moved; one solid's colour, name and the file's title; no colour, no material; some coloured, some not; names escaped and numbered; `printer=` warns per part; mistakes; STL and GLB still save one |
| `solid/tests/test_solid_slicers.py` | PrusaSlicer and Slic3r, where installed: `--info` sizes of three objects, and a cone sliced to G-code is the right way up (wide layers at the bottom, its tip on top, 30 mm tall). Skipped where they are not installed; CI does not install them |
| `solid/tests/test_solid_resource.py` | The mesh resource: metres, dtypes, physics' key, kept on the solid, each approximation and its size; the contract (render reads the scene's resource, it crosses the wire unchanged, draw reads a labelled simplification); draw with several solids; drawing never changes what is saved |
| `solid/tests/test_solid_engine_status.py` | Each engine status a solid can reach, through `save()`, `is_printable()` and every other way in; the message guesses no cause; an empty solid is not a failure |
| `solid/tests/test_solid_round_trip.py` | Several parts in a `.glb`, `solid.load()`, and two files written by Blender 5.3.1 |
| `solid/tests/test_solid_glb.py` | The GLB layout, the mesh bytes and key in it, z-up turned to y-up, the message for a wrong ending |
| `solid/tests/test_solid_boundaries.py` | manifold3d only in `_engine.py`, numpy only in `_raster.py` |
| `tests/test_boundaries.py`, `tests/test_play.py` (core) | The core never imports manifold3d, numpy or the library; without funground-solid, `from funground import solid` says it is a separate install |

## Adding a primitive

1. A frozen dataclass in `_model.py`, with its numbers checked by `number()` and `positive()`.
2. A branch in `_engine._build()` that makes the manifold3d object.
3. A function in `__init__.py` with a docstring in the house format (summary, Arguments, Returns, Example), and its
   name in `__all__`. **The maintainer approves every public name** (ADR-007), so propose it in the names note first.
4. Tests: its size and volume against the formula, and a printable check.

## Limits, known and accepted

- **No textures and no transparency** in pictures; one colour per solid.
- **No reflections, no bounced light** (*global illumination*): the fill light stands in for it.
- **Outlines are found in pixels**, so a line can break on a very thin sliver seen edge-on.
- **Not a game engine.** Scenes, cameras that move every frame, and lights as objects are outside ADR-009; a
  real-time 3D engine is a separate decision (D-223 asks it).
