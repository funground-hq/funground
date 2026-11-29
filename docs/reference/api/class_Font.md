<a id="cls-Font"></a>
# `Font`

Part of the [API reference](../API.md).

```py
Font(name: 'str') -> 'None'
```

A font that you can pass to f.text_font(), or ask questions about.

You get one from f.load_font(path) (a font file), f.system_font(name) (a font installed on this
computer) or f.current_font() (the font in use now). The font's name, which funground uses to find it,
is font.name: the file name, or the file name with ~2, ~3 and so on when two files share a name. A
font from a collection (.ttc) file has # and the face number after the file name.

Two fonts are equal when they have the same name.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
face = f.load_font("DejaVuSans.ttf")    # a font file next to your sketch
f.text_font(face, 40)
f.text("Hello", 40, 100)
print(face.family(), face.style())
```

<a id="cls-Font-contains"></a>
## `Font.contains`

```py
Font.contains(text: 'str') -> 'bool'
```

Whether the font has a shape for every character of some text.

Spaces count. A new line is ignored.

| Argument | Meaning |
|---|---|
| `text` | the text to check. |

**Returns.** True when every character has a shape in the font, otherwise False.

```py
import funground as f

if not f.current_font().contains("hello"):
    print("some letters are missing")
else:
    print("every letter is there")
```

See also: [`features`](#cls-Font-features), [`family`](#cls-Font-family).

<a id="cls-Font-family"></a>
## `Font.family`

```py
Font.family() -> 'str'
```

The family name of the font, as written in the font file.

**Returns.** the name, such as "DejaVu Sans".

```py
import funground as f

print(f.current_font().family())
```

See also: [`style`](#cls-Font-style), [`variations`](#cls-Font-variations), [`features`](#cls-Font-features).

<a id="cls-Font-features"></a>
## `Font.features`

```py
Font.features() -> 'list[str]'
```

The OpenType features that the font has.

Use f.text_features() to turn one on or off.

**Returns.** a sorted list of four-letter tags, such as ["kern", "liga"].

```py
import funground as f

print(f.current_font().features())
```

See also: [`variations`](#cls-Font-variations), [`contains`](#cls-Font-contains).

<a id="cls-Font-style"></a>
## `Font.style`

```py
Font.style() -> 'str'
```

The style name of the font, as written in the font file.

**Returns.** the name, such as "Bold" or "Book".

```py
import funground as f

print(f.current_font().style())
```

See also: [`family`](#cls-Font-family).

<a id="cls-Font-variations"></a>
## `Font.variations`

```py
Font.variations() -> 'dict[str, tuple[float, float, float]]'
```

The axes of a variable font and how far each one can go.

An ordinary font has none. Use f.font_variations() to set an axis.

**Returns.** a dictionary from the axis tag, such as "wght", to (minimum, default, maximum). It is {} for a font that is not variable.

```py
import funground as f

for tag, (low, normal, high) in f.current_font().variations().items():
    print(tag, low, normal, high)
print("done")
```

See also: [`features`](#cls-Font-features), [`family`](#cls-Font-family).
