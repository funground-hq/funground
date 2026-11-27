<a id="marks"></a>
# Marks

Part of the [API reference](../API.md).

<a id="fn-mark"></a>
## `f.mark`

```py
f.mark(path: 'PathBuilder | str | None' = None, *, fill: 'Color | None' = <not given>, stroke: 'Color | None' = <not given>, stroke_width: 'float | None' = None) -> 'Mark'
```

Make a mark: a drawing kept as a value, to place as often as you like.

Use it with ``with``: ``with f.mark() as m:`` records the drawing calls in the block instead of drawing them. Each part keeps the fill, stroke and font it was drawn with. The block starts with the current style and no transform, so (0, 0) is the mark's own origin. When it ends, the transform, style and clip are exactly as before, even after an error. Then m.place(x, y) draws the mark. Inside the block you cannot open a layer, make controls, save files, or read or change pixels.

Give a path instead to make a mark from it at once. It is filled (if closed) and stroked with the current style, changed by fill, stroke and stroke_width when you give them.

Give the name of an SVG file to make a mark of its shapes, each with the file's own colours. A name that is not a full path is looked for next to the sketch first, as load_svg() does. The mark's origin is the file's top-left corner.

A mark stays sharp at any size, and stays real shapes and text in a saved PDF or SVG. It cannot be changed once it is made.

| Argument | Meaning |
|---|---|
| `path` | a path made with f.path(), or the name of an .svg file. Leave it out to record a block. |
| `fill` | the fill for a path, as fill() takes it. None means no fill. Left out, it is the current fill. |
| `stroke` | the stroke for a path, as stroke() takes it. None means no stroke. Left out, it is the current stroke. |
| `stroke_width` | the stroke width for a path. Left out (None), it is the current width. |

**Returns.** A Mark, with place(), bounds(), width, height and is_empty.

**Raises.**

- `TypeError`: path is not a path or a file name, or fill, stroke or stroke_width is given without a path.
- `ValueError`: the file name does not end in ".svg", or the file is not an SVG file.
- `FileNotFoundError`: the SVG file is not there.

```py
leaf = f.mark(f.path().ellipse(0, 0, 40, 16), fill="olive", stroke=None)
badge = f.mark("badge.svg")
with f.mark() as flower:
    f.fill("gold")
    f.circle(0, 0, 24)
flower.place(100, 100)
```

See also: [`path`](paths_and_clipping.md#fn-path), [`load_svg`](images_and_svg.md#fn-load_svg), [`saved_state`](transforms_and_the_state_stack.md#fn-saved_state), [`layer`](pictures_and_layers.md#fn-layer).
