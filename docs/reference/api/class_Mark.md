<a id="cls-Mark"></a>
# `Mark`

Part of the [API reference](../API.md).

```py
Mark() -> 'None'
```

A drawing kept as a value, which you can place as often as you like.

Make one with a block: ``with f.mark() as m:``. The drawing calls inside the block are recorded, not
drawn, each with the fill, stroke and font it was drawn with. Or make one from a path with
f.mark(path, fill=..., stroke=...). Then m.place(x, y) draws it, with its own origin (0, 0) at
(x, y), and with any scale, rotation and opacity.

A mark keeps the drawing steps, not pixels. It is sharp at any size on screen, and real shapes and
text in a saved PDF or SVG. A finished mark cannot be changed, and placing it never changes it. To
make a variation, make a new mark, for example in a function that takes the parts that vary.

A mark's block starts with the current style and with no transform, so its coordinates are its own.
When the block ends, the transform, style and clip are exactly as before it, even if the block
raised an error. Inside the block you cannot open a layer, make controls, save files or read pixels.

```py
import funground as f

f.size(400, 300)
f.background("white")
with f.mark() as flower:
    for a in range(0, 360, 60):
        with f.saved_state():
            f.rotate(a)
            f.fill("tomato")
            f.ellipse(0, -30, 18, 40)
    f.fill("gold")
    f.circle(0, 0, 24)
flower.place(100, 150)
flower.place(280, 150, scale=0.5, rotate=15, opacity=0.6)
```

<a id="cls-Mark-bounds"></a>
## `Mark.bounds`

```py
Mark.bounds() -> 'tuple[float, float, float, float] | None'
```

Return the area the mark covers, in its own coordinates.

The area includes stroke widths, joins and caps, and text. It is never smaller than what the mark
paints, and at most a tiny bit larger. The mark's origin (0, 0) is where place() puts (x, y), so x
and y are often negative.

**Returns.** (x, y, w, h): the left, the top, the width and the height. None for an empty mark.

**Raises.**

- `RuntimeError`: the mark is unfinished.

```py
import funground as f

f.size(400, 300)
with f.mark() as flower:
    f.circle(0, 0, 48)
x, y, w, h = flower.bounds()    # the box round the mark
print(x, y, w, h)
```

See also: [`width`](#cls-Mark-width), [`height`](#cls-Mark-height), [`is_empty`](#cls-Mark-is_empty), [`place`](#cls-Mark-place).

<a id="cls-Mark-height"></a>
## `Mark.height`

```py
Mark.height  # property
```

The height of the area the mark covers, from bounds(); 0 for an empty mark.

**Raises.**

- `RuntimeError`: the mark is unfinished.

```py
import funground as f

with f.mark() as flower:
    f.circle(0, 0, 48)
f.size(400, int(flower.height) + 20)    # a canvas just tall enough
f.background("white")
flower.place(200, f.height / 2)
```

See also: [`width`](#cls-Mark-width), [`bounds`](#cls-Mark-bounds).

<a id="cls-Mark-is_empty"></a>
## `Mark.is_empty`

```py
Mark.is_empty  # property
```

Whether the mark paints nothing.

**Returns.** True when the mark paints nothing (and bounds() is None), otherwise False.

**Raises.**

- `RuntimeError`: the mark is unfinished.

```py
import funground as f

f.size(400, 300)
f.background("white")
with f.mark() as flower:
    f.circle(0, 0, 48)
if not flower.is_empty:
    flower.place(100, 100)
```

See also: [`bounds`](#cls-Mark-bounds).

<a id="cls-Mark-place"></a>
## `Mark.place`

```py
Mark.place(x: 'float', y: 'float', *, scale: 'float | tuple[float, float] | None' = None, rotate: 'float' = 0, opacity: 'float' = 1, anchor: 'CONSTANTS.ANCHOR' = 'origin', width: 'float | None' = None, height: 'float | None' = None, style: 'CONSTANTS.MARK_STYLE' = 'own') -> 'None'
```

Draw the mark now, with its origin at (x, y).

The mark follows the current transform and clip, so it works inside saved_state() and translate(), inside a layer block, and inside another mark's block (marks can be made of marks). The mark itself never changes.

The mark is moved to (x, y), then turned by rotate, then sized by scale, all around the anchor point. So with anchor="center" the centre of the mark lands on (x, y) and stays there.

width and height size the mark from its bounds, keeping its proportions. Give one of them, and the mark is scaled to that width or height. Give both, and the mark is scaled to fit inside a box of that size and centred in it; then anchor places the box ("origin" counts as "top-left"). This happens before rotate.

style="own" (the default) draws every part with the style it was recorded with. style="current" draws every part with the style in force now instead, so f.fill("black") then place(..., style="current") gives a black silhouette. It replaces, for each part: on closed shapes and paths, the fill, stroke, stroke width, caps, joins, miter limit and dash (a gradient fill too, and no_fill() or no_stroke() now take the fill or stroke away); on lines and open paths, the stroke, its width, caps and dash; on text, its colour, which comes from the fill as text() does (font, size and shaping stay). Pictures are unchanged. Marks inside the mark follow the same rules. Blend mode and opacity never come from the current style: opacity is the argument here.

| Argument | Meaning |
|---|---|
| `x`, `y` | where the anchor point lands. |
| `scale` | one number to size both ways, or two as (sx, sy). Left out (None), the mark keeps its own size. A negative number mirrors it. 0 is an error. |
| `rotate` | degrees to turn, clockwise on screen. |
| `opacity` | from 0 (invisible) to 1 (solid, the default). The whole mark fades as one piece, so its overlapping parts do not show through each other. |
| `anchor` | which point of the mark lands on (x, y). "origin" (the default) is the mark's own (0, 0). The others use bounds(): "center", "top-left", "top", "top-right", "left", "right", "bottom-left", "bottom" and "bottom-right". |
| `width`, `height` | the size to make the mark, in pixels, keeping its proportions (see above). They cannot be used with scale. |
| `style` | "own" (the default) or "current" (see above). |

**The words for `anchor`.**

| Word | What it does |
|---|---|
| `"origin"` | The mark's own (0, 0): the point it was drawn around. The default. |
| `"center"` | The middle of the mark's bounds(). |
| `"top-left"` | The top-left corner of the bounds. |
| `"top"` | The middle of the top edge. |
| `"top-right"` | The top-right corner. |
| `"left"` | The middle of the left edge. |
| `"right"` | The middle of the right edge. |
| `"bottom-left"` | The bottom-left corner. |
| `"bottom"` | The middle of the bottom edge. |
| `"bottom-right"` | The bottom-right corner. |

**Raises.**

- `RuntimeError`: the mark is unfinished, or still being recorded.
- `ValueError`: the anchor or style is unknown, the mark is empty and the anchor is not "origin" or a width or height is given, opacity is outside 0 to 1, scale is 0, width or height is not above 0, or scale is given with width or height.
- `TypeError`: a number is not a number.

```py
import funground as f

f.size(400, 300)
f.background("white")
with f.mark() as flower:
    f.fill("gold")
    f.circle(0, 0, 48)
flower.place(80, 80)
flower.place(280, 80, scale=0.5, rotate=15, opacity=0.6)
flower.place(80, 200, anchor="center", width=80)
f.fill("black")
flower.place(280, 200, style="current")    # drawn in the colour now set
```

See also: [`mark`](marks.md#fn-mark), [`bounds`](#cls-Mark-bounds), [`saved_state`](transforms_and_the_state_stack.md#fn-saved_state).

<a id="cls-Mark-width"></a>
## `Mark.width`

```py
Mark.width  # property
```

The width of the area the mark covers, from bounds(); 0 for an empty mark.

**Raises.**

- `RuntimeError`: the mark is unfinished.

```py
import funground as f

f.size(400, 300)
f.background("white")
with f.mark() as flower:
    f.circle(0, 0, 48)
gap = flower.width + 10    # space the marks out by their width
for i in range(3):
    flower.place(60 + i * gap, 150)
```

See also: [`height`](#cls-Mark-height), [`bounds`](#cls-Mark-bounds).
