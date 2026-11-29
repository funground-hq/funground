<a id="cls-Checkbox"></a>
# `Checkbox`

Part of the [API reference](../API.md).

```py
Checkbox(label, checked=False) -> 'None'
```

A box that is ticked or not. You click it in the panel below the canvas.

You get one from f.create_checkbox(label, checked). Make it in setup(). In draw(), read it with
box.checked().

```py
import funground as f

f.size(400, 300)
grid = f.create_checkbox("Show grid", True)

def draw():
    f.background("white")
    if grid.checked():
        f.line(0, 150, 400, 150)
    f.circle(200, 150, 100)

f.run()
```

<a id="cls-Checkbox-checked"></a>
## `Checkbox.checked`

```py
Checkbox.checked(b=<not given>)
```

Read whether the box is ticked, or tick or untick it.

| Argument | Meaning |
|---|---|
| `b` | True to tick it, False to untick it. Leave it out to read. |

**Returns.** True or False when you leave b out. None when you set it.

```py
import funground as f

f.size(400, 300)
box = f.create_checkbox("Fill", True)
if box.checked():
    box.checked(False)    # untick it
print(box.checked())    # False
```

See also: [`create_checkbox`](interaction_and_controls.md#fn-create_checkbox).

<a id="cls-Checkbox-label"></a>
## `Checkbox.label`

```py
Checkbox.label  # property
```

The text shown beside the control.

**Returns.** the label, or "" when it has none.

```py
import funground as f

f.size(400, 300)
box = f.create_checkbox("Show grid")
print(box.label)    # Show grid
```

See also: [`create_slider`](interaction_and_controls.md#fn-create_slider), [`create_checkbox`](interaction_and_controls.md#fn-create_checkbox), [`create_button`](interaction_and_controls.md#fn-create_button).

<a id="cls-Checkbox-visible"></a>
## `Checkbox.visible`

```py
Checkbox.visible(flag=<not given>)
```

Read whether the control is shown, or hide or show it.

A hidden control is not drawn and cannot be pressed, dragged or clicked. Its space in the panel stays
blank, so the panel keeps its height and nothing moves when you show it again. It keeps its value.
value(), checked() and clicked() still work while it is hidden. You can call visible() in draw().

| Argument | Meaning |
|---|---|
| `flag` | True to show the control, False to hide it. Leave it out to read. |

**Returns.** True or False when you leave flag out. None when you set it.

```py
import funground as f

f.size(400, 300)
size = f.create_slider(10, 100, 50)
size.visible(False)
print(size.visible())    # False
```

See also: `value`, [`checked`](#cls-Checkbox-checked), [`create_slider`](interaction_and_controls.md#fn-create_slider).
