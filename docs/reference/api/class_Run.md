<a id="cls-Run"></a>
# `Run`

Part of the [API reference](../API.md).

```py
Run(text: 'str', font: 'str | None' = None, size: 'float | None' = None, style: 'str | None' = None, color: 'Color | None' = None, tracking: 'float | None' = None, features: 'tuple | None' = None, variations: 'tuple | None' = None) -> None
```

One piece of a FormattedString: some text and the settings that were given for it.

You get the runs of a FormattedString from its runs property. A run is read-only. The fields are
text, font (the name of the font, or None), size, style, color, tracking, features and variations. A
field that is None was not given, so it follows the drawing state when the text is drawn.

```py
import funground as f

line = f.FormattedString().append("Hello ", size=40).append("world", style="bold")
for run in line.runs:
    print(run.text, run.size)
```

<a id="cls-Run-apply"></a>
## `Run.apply`

```py
Run.apply(state)
```

Work out the drawing state for this run.

funground uses it when it draws formatted text. You do not need to call it.

| Argument | Meaning |
|---|---|
| `state` | a drawing state, the current settings for fill, text and so on. |

**Returns.** a drawing state: the one you gave, with this run's own settings put on top.

See also: [`with_text`](#cls-Run-with_text).

<a id="cls-Run-with_text"></a>
## `Run.with_text`

```py
Run.with_text(text: 'str') -> "'Run'"
```

Make a new run with the same settings and different text.

funground uses it when it breaks text into lines. You do not need to call it.

| Argument | Meaning |
|---|---|
| `text` | the new text. |

**Returns.** a new Run.

See also: [`apply`](#cls-Run-apply).
