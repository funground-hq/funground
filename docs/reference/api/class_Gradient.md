<a id="cls-Gradient"></a>
# `Gradient`

Part of the [API reference](../API.md).

```py
Gradient(kind: 'str', points: 'tuple[float, ...]', stops: 'tuple[tuple[float, Color], ...]') -> None
```

A blend of colours that you can use in place of a colour.

You get one from f.linear_gradient() (colours along a line) and f.radial_gradient() (colours outward
from a centre). Give it to fill(), stroke() or background(). It is read in the drawing space of the
moment you draw the shape, so it follows translate(), rotate() and scale() like the shape does. In a
PDF or SVG file it stays a true gradient.

A gradient cannot be changed.

| Attribute | Meaning |
|---|---|
| `kind` | "linear" or "radial". |
| `points` | x1, y1, x2, y2 for a linear gradient, and x, y, radius for a radial one. |
| `stops` | a tuple of (position, colour) pairs, with positions from 0 to 1. |

```py
import funground as f

f.size(400, 300)
sky = f.linear_gradient(0, 0, 0, 300, ["navy", "skyblue"])
f.background(sky)
```
