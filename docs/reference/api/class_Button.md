<a id="cls-Button"></a>
# `Button`

Part of the [API reference](../API.md).

```py
Button(label) -> 'None'
```

A button that you click in the panel below the canvas.

You get one from f.create_button(label). Make it in setup(). In draw(), ask button.clicked(). It is True
once for each click.

```py
import funground as f

f.size(400, 300)
again = f.create_button("Again")

def draw():
    f.circle(f.mouse_x, f.mouse_y, 20)
    if again.clicked():
        f.background("white")

f.run()
```

<a id="cls-Button-clicked"></a>
## `Button.clicked`

```py
Button.clicked() -> 'bool'
```

Whether the button was clicked since you last asked.

It is True once for each click. Asking again straight away gives False.

**Returns.** True if there was a click since the last time you asked, otherwise False.

```py
import funground as f

f.size(400, 300)
again = f.create_button("Again")

def draw():
    f.circle(f.mouse_x, f.mouse_y, 20)
    if again.clicked():
        f.background("white")

f.run()
```

See also: [`create_button`](interaction_and_controls.md#fn-create_button).

<a id="cls-Button-label"></a>
## `Button.label`

```py
Button.label  # property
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

<a id="cls-Button-visible"></a>
## `Button.visible`

```py
Button.visible(flag=<not given>)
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

See also: `value`, `checked`, [`create_slider`](interaction_and_controls.md#fn-create_slider).
