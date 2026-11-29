<a id="cls-FormattedString"></a>
# `FormattedString`

Part of the [API reference](../API.md).

```py
FormattedString() -> 'None'
```

Text made of runs, where each run can have its own font, size, style, colour and so on.

Make an empty one with f.FormattedString(), then add runs with append(). Draw it with f.text() or
f.text_box() in place of an ordinary string. f.text_box() gives back what did not fit as a
FormattedString, and its runs keep their settings.

A setting that you leave out for a run is not fixed. It follows the drawing state when the text is
drawn, so a push() or a text_size() still reaches it.

str(line) is the plain text, len(line) is the number of characters, and a + b joins two formatted
strings (or a formatted string and an ordinary string) into a new one.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
line = f.FormattedString()
line.append("big ", size=60, color="tomato")
line.append("and small", size=20)
f.text(line, 20, 100)
```

<a id="cls-FormattedString-append"></a>
## `FormattedString.append`

```py
FormattedString.append(text: 'object', font=None, size: 'float | None' = None, style: 'CONSTANTS.STYLE | None' = None, color=None, tracking: 'float | None' = None, features: 'dict | None' = None, variations: 'dict | None' = None) -> "'FormattedString'"
```

Add a run of text to the end.

Every setting you give belongs to this run. A setting you leave out follows the drawing state when
the text is drawn. Numbers for the colour are read in the colour mode of the moment you call append().

| Argument | Meaning |
|---|---|
| `text` | what to add. It is turned into text with str(). Empty text adds no run. |
| `font` | a font from f.load_font(), or the path of a font file. |
| `size` | the text size in pixels, more than 0. |
| `style` | "normal", "bold", "italic" or "bold_italic". It is for the built-in font only. |
| `color` | the colour of this run. Any colour that f.fill() takes. |
| `tracking` | the extra space after every letter, in pixels. |
| `features` | a dictionary of OpenType features to turn on or off, like {"liga": False}. |
| `variations` | a dictionary of axes of a variable font, like {"wght": 700}. |

**The words for `style`.**

| Word | What it does |
|---|---|
| `"normal"` | Upright letters of the usual weight. The default. |
| `"bold"` | Thicker, heavier letters, for emphasis and headlines. |
| `"italic"` | Letters slanted to the right (the built-in font's oblique). |
| `"bold_italic"` | Bold and slanted. |

**Returns.** this same FormattedString, so calls can chain.

**Raises.**

- `TypeError`: if font, size, tracking, features or variations is of the wrong kind.
- `ValueError`: if size is 0 or less, or style is not one of the four.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
line = f.FormattedString()
line.append("Hello ", size=40).append("world", style="bold", color="navy")
f.text(line, 20, 100)
```

See also: [`runs`](#cls-FormattedString-runs), [`text`](text_and_fonts.md#fn-text).

<a id="cls-FormattedString-lines"></a>
## `FormattedString.lines`

```py
FormattedString.lines() -> 'list[list[tuple[str, int | None]]]'
```

Split the text at every new line.

funground uses it when it draws text. You do not need to call it.

**Returns.** a list of lines. Each line is a list of (text, run index) pieces.

See also: [`wrap`](#cls-FormattedString-wrap).

<a id="cls-FormattedString-runs"></a>
## `FormattedString.runs`

```py
FormattedString.runs  # property
```

The runs, in order.

**Returns.** a tuple of Run objects.

```py
import funground as f

line = f.FormattedString().append("a").append("b", size=30)
print(len(line.runs))    # 2
```

See also: [`append`](#cls-FormattedString-append).

<a id="cls-FormattedString-wrap"></a>
## `FormattedString.wrap`

```py
FormattedString.wrap(fits) -> 'tuple[list[list[tuple[str, int | None]]], list[int]]'
```

Break the text into lines that fit, at spaces.

funground uses it when it draws text in a box. You do not need to call it. A word that does not fit
in the rest of the line is broken at a soft hyphen (U+00AD), if it has one that lets the first part
and a hyphen fit; the hyphen is in the look of the run that the soft hyphen is in. A word that is
wider than the box is broken between letters. A blank line keeps one empty piece, so that it still
has a height.

| Argument | Meaning |
|---|---|
| `fits` | a function that takes a candidate line, a list of (text, run index) pieces, and says whether it is narrow enough. None means no wrapping, only new lines. |

**Returns.** (lines, starts). lines is a list of lines, each a list of (text, run index) pieces. starts[i] is the character where line i begins.

See also: [`lines`](#cls-FormattedString-lines).
