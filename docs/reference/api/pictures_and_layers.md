<a id="pictures-and-layers"></a>
# Pictures and layers

Part of the [API reference](../API.md).

<a id="fn-create_graphics"></a>
## `f.create_graphics`

```py
f.create_graphics(width: 'int', height: 'int') -> 'Picture'
```

Make a picture: an off-screen canvas.

It starts transparent. It has the same drawing commands as f (fill, circle, text, push, pop, transforms, clip and more) but its own state, transform and pixels. Nothing about it resets between frames. Draw it on the canvas with image().

| Argument | Meaning |
|---|---|
| `width`, `height` | the size in pixels. |

**Returns.** A Picture, with width and height, the drawing commands, get(), set(), copy(), resize(w, h), mask(other), filter(), load_pixels(), pixels, update_pixels() and save(path).

```py
import funground as f

f.size(400, 300)
f.background("white")
g = f.create_graphics(200, 100)    # a picture of its own
g.fill("tomato")
g.circle(100, 50, 80)
f.image(g, 100, 100)
```

See also: [`image`](images_and_svg.md#fn-image), [`layer`](#fn-layer), [`load_image`](images_and_svg.md#fn-load_image).

<a id="fn-layer"></a>
## `f.layer`

```py
f.layer(name: 'str') -> 'Picture'
```

Return the layer with a given name, and make it if it is new.

A layer is a see-through picture the size of the canvas. Use it with ``with``: everything drawn inside the block goes to the layer. Layers are put over the canvas in the order they were first made. A layer keeps its drawing from frame to frame until you call background() or clear() inside it. Inside the block, f.width, f.mouse_x, random() and the like keep their canvas meaning. Layers do not nest. In a saved PDF or SVG each layer is a real, named layer.

| Argument | Meaning |
|---|---|
| `name` | a name in quotes. It must not be empty. |

**Returns.** A Picture, so ``with f.layer("sky") as sky:`` gives you sky.get(), sky.filter() and sky.save().

**Raises.**

- `RuntimeError`: a layer block is already open.
- `ValueError`: the name is empty.

```py
import funground as f

f.size(400, 300)
with f.layer("sky"):
    f.background("skyblue")
with f.layer("sun"):    # layers lie over the canvas, in the order they were made
    f.fill("gold")
    f.circle(200, 150, 100)
```

See also: [`hide_layer`](#fn-hide_layer), [`show_layer`](#fn-show_layer), [`create_graphics`](#fn-create_graphics).

<a id="fn-hide_layer"></a>
## `f.hide_layer`

```py
f.hide_layer(name: 'str') -> 'None'
```

Stop showing a layer.

It keeps its drawing, and show_layer() brings it back. A hidden layer is left out of the window, a PNG and get(). It is kept in a PDF or SVG, switched off.

| Argument | Meaning |
|---|---|
| `name` | the layer's name. |

**Raises.**

- `ValueError`: there is no layer with that name.

See also: [`show_layer`](#fn-show_layer), [`layer`](#fn-layer).

<a id="fn-show_layer"></a>
## `f.show_layer`

```py
f.show_layer(name: 'str') -> 'None'
```

Show a layer that hide_layer() hid.

| Argument | Meaning |
|---|---|
| `name` | the layer's name. |

**Raises.**

- `ValueError`: there is no layer with that name.

See also: [`hide_layer`](#fn-hide_layer), [`layer`](#fn-layer).
