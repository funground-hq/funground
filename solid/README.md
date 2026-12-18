# funground-solid

The solid library for [funground](https://github.com/funground-hq/funground): make objects to 3D print in code,
see them on the canvas with light and shadow, and save 3MF or STL files for a slicer. Sizes are millimetres; z is up.

> **Not yet released.** The names follow D-222, the maintainer's choice of the solid library's names, 17 Dec 2026.

```sh
python -m pip install funground-solid
```

It brings funground, [manifold3d](https://github.com/elalish/manifold) (Apache-2.0; the geometry) and numpy (the
picture renderer).

```python
import funground as f
from funground import solid

f.text_size(12)
f.text_align("center", "center")
tag = (solid.box(50, 22, 3).translate(-25, -11, 0)
       - solid.cylinder(5, 6).translate(-20, 0, -1)
       + solid.extrude(f.text_path("Asha", 0, 0), 2).translate(0, 0, 3))
tag.save("tag.3mf")                                       # open it in your slicer

f.size(500, 400)
f.image(solid.render(tag, 500, 400, color="darkorange"), 0, 0)
f.show()
```

| Make | See | Save |
|---|---|---|
| `box`, `cylinder`, `sphere`, `extrude`, `revolve` | `solid.draw()`: quick, follows the mouse | `.save("name.3mf")` or `.stl`; `.glb` for a 3D viewer |
| `+` join, `-` cut, `&` keep the overlap | `solid.render()`: a picture with a sun and shadows; styles shaded, clay, lines | `picture.save("name.png")` |
| `.translate`, `.rotate`, `.scale`, `.centered()`, `.on_bed()`, `.size`, `.volume`, `.is_printable()` | any view: `turn`, `tilt`, `perspective`, `sun` | |

The pages for learners, designers, architects and developers are in
[docs/solid/](https://github.com/funground-hq/funground/tree/main/docs/solid), and six examples in
[examples/make/solid/](https://github.com/funground-hq/funground/tree/main/examples/make/solid).

## Where it lives

In the funground repository, in `solid/`, as funground-ml is in `ml/` (D-224). The core has a stub,
`funground/solid/__init__.py`, so that `from funground import solid` works once this package is installed, and says
it is a separate install when it is not. The core never imports manifold3d or numpy.

Licence: LGPL-2.1-only, as funground.
