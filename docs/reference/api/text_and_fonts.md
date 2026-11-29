<a id="text-and-fonts"></a>
# Text and fonts

Part of the [API reference](../API.md).

<a id="fn-text"></a>
## `f.text`

```py
f.text(message: 'object', x: 'float', y: 'float', color: 'Color | None' = None) -> 'None'
```

Draw text.

By default (x, y) is the top-left corner of the text; text_align() can change that. Soft hyphens (U+00AD) in the message are not drawn. The text uses the fill colour. If there is no fill it uses the stroke colour, and if there is neither it is white. A new line in the message starts a new line of text. The default size is 20 (see text_size).

| Argument | Meaning |
|---|---|
| `message` | what to write. Any value works: str() is applied. A FormattedString gives each part its own look. |
| `x`, `y` | the position, in pixels. |
| `color` | a colour for this text only, in any form that fill() takes. The default None uses the fill. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
f.text("Hello", 30, 60)
f.text(f.frame_count, 30, 120, color="navy")
```

See also: [`text_size`](#fn-text_size), [`text_align`](#fn-text_align), [`text_width`](#fn-text_width), [`text_box`](#fn-text_box), [`text_font`](#fn-text_font), [`FormattedString`](class_FormattedString.md#cls-FormattedString).

<a id="fn-text_align"></a>
## `f.text_align`

```py
f.text_align(horizontal: 'CONSTANTS.ALIGN', vertical: 'CONSTANTS.ALIGN | None' = None) -> 'None'
```

Choose which point of the text (x, y) means.

The default is left and top. The choice is saved by push() and brought back by pop().

"justify" is for text_box(): each line is stretched to the width of the box by making the spaces between the words wider, except the last line of a paragraph and a line of one word, which stay on the left. In text() there is no box, so "justify" sets the text on the left.

| Argument | Meaning |
|---|---|
| `horizontal` | "left" (the default), "center", "right" or "justify". |
| `vertical` | "top" (the default), "center", "baseline" or "bottom". Leave it out to keep the current choice. |

**The words for `horizontal`.**

| Word | What it does |
|---|---|
| `"left"` | x is where the text starts; it runs to the right. The default. |
| `"center"` | x is the middle of the text. |
| `"right"` | x is where the text ends. |
| `"justify"` | In text_box(), each line is stretched to the box's width by widening the spaces, except the last line of a paragraph and a line of one word. In text() the same as left. |

**The words for `vertical`.**

| Word | What it does |
|---|---|
| `"top"` | y is the top of the text: the tallest letters' height (the font's ascent). The default. |
| `"center"` | y is halfway between the top and the bottom. |
| `"baseline"` | y is the line the letters stand on; the tails of g, p and y hang below it. Lines of text in different sizes line up on their baselines. |
| `"bottom"` | y is the bottom of the text: below the tails of g, p and y (the font's descent). |

**Raises.**

- `ValueError`: a word is not one of those.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
f.text_align("center", "center")
f.text("Middle", f.width / 2, f.height / 2)
```

See also: [`text`](#fn-text), [`text_box`](#fn-text_box), [`text_width`](#fn-text_width).

<a id="fn-text_ascent"></a>
## `f.text_ascent`

```py
f.text_ascent() -> 'float'
```

Return how far letters reach above the baseline, in pixels.

It is measured at the current text size and font.

See also: [`text_descent`](#fn-text_descent), [`text_size`](#fn-text_size).

<a id="fn-text_descent"></a>
## `f.text_descent`

```py
f.text_descent() -> 'float'
```

Return how far letters such as g and y reach below the baseline, in pixels.

It is measured at the current text size and font.

See also: [`text_ascent`](#fn-text_ascent), [`text_size`](#fn-text_size).

<a id="fn-text_leading"></a>
## `f.text_leading`

```py
f.text_leading(leading: 'float | None') -> 'None'
```

Set the distance from one line's baseline to the next.

It matters when a message has several lines, and in text_box().

| Argument | Meaning |
|---|---|
| `leading` | the distance in pixels, 0 or more. None (the default behaviour) means automatic: 1.25 times the text size. |

**Raises.**

- `ValueError`: leading is negative.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
f.text_leading(40)    # 40 pixels from one line to the next
f.text("one\ntwo\nthree", 40, 60)
```

See also: [`text_size`](#fn-text_size), [`text`](#fn-text), [`text_box`](#fn-text_box).

<a id="fn-text_box"></a>
## `f.text_box`

```py
f.text_box(message: 'object', x: 'float', y: 'float', width: 'float', height: 'float | None' = None, color: 'Color | None' = None) -> 'str | FormattedString'
```

Draw text wrapped inside a box, and return whatever did not fit.

Words are moved to a new line when they would pass the right edge. With a height, only the lines that fit are drawn: each line takes one leading (text_leading(), automatically 1.25 times the text size), so three lines with a leading of 100 fit a box 300 high, as in DrawBot and InDesign. Give the returned text to another box to flow a story across columns.

With f.text_align("justify") each line is stretched to the width of the box, except the last line of each paragraph. A soft hyphen, the character U+00AD (written "\u00ad" in Python), marks a place where a long word may break: when a word does not fit in the rest of a line, it is broken at the last soft hyphen that fits, and a hyphen is drawn there. A soft hyphen that is not used is not drawn and has no width.

| Argument | Meaning |
|---|---|
| `message` | the text, a string or a FormattedString. |
| `x`, `y` | the top-left corner of the box. |
| `width` | the width of the box, in pixels. It must be above 0. |
| `height` | the height of the box, in pixels, 0 or more. None (the default) means no limit. |
| `color` | a colour for this text only. The default None uses the fill, as text() does. |

**Returns.** The text that did not fit: a string, or a FormattedString if you gave one. It is "" when everything fitted.

**Raises.**

- `ValueError`: the width is not above 0, or the height is negative.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
rest = f.text_box("A long story that wraps inside a box.", 40, 60, 200, 100)
print(repr(rest))    # the words that did not fit, if any
```

See also: [`text`](#fn-text), [`text_align`](#fn-text_align), [`text_width`](#fn-text_width), [`text_leading`](#fn-text_leading), [`FormattedString`](class_FormattedString.md#cls-FormattedString).

<a id="fn-text_path"></a>
## `f.text_path`

```py
f.text_path(message: 'object', x: 'float', y: 'float') -> 'PathBuilder'
```

Return the outlines of some text as a path.

It is set with the current font, style, size, alignment and leading, just like text(). The path has no colour, and it is not moved by the current transform until you draw it. You can cut it, outline it, fill it, or clip with it.

| Argument | Meaning |
|---|---|
| `message` | what to write. Any value works, or a FormattedString. |
| `x`, `y` | the position, as for text(). |

**Returns.** A path (like f.path()). Draw it with draw_path(), or use union(), intersection(), expand_stroke() and so on.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("navy")
f.text_size(120)
f.draw_path(f.text_path("Hi", 60, 180))
```

See also: [`text`](#fn-text), [`text_to_points`](#fn-text_to_points), [`draw_path`](paths_and_clipping.md#fn-draw_path), [`clip`](paths_and_clipping.md#fn-clip).

<a id="fn-text_to_points"></a>
## `f.text_to_points`

```py
f.text_to_points(message: 'object', x: 'float', y: 'float', spacing: 'float' = 5) -> 'list[tuple[float, float]]'
```

Return points along the outlines of some text.

It draws nothing. Each outline starts at its first point, and curves are measured along the curve. An empty message gives an empty list.

| Argument | Meaning |
|---|---|
| `message` | what to write, as for text(). |
| `x`, `y` | the position, as for text(). |
| `spacing` | the distance between points, in pixels. The default is 5. It must be above 0. |

**Returns.** A list of (x, y) tuples.

**Raises.**

- `ValueError`: spacing is 0 or less.
- `TypeError`: spacing is not a number.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("tomato")
f.text_size(120)
for x, y in f.text_to_points("hi", 60, 180, 8):
    f.circle(x, y, 5)
```

See also: [`text_path`](#fn-text_path), [`text`](#fn-text).

<a id="fn-current_font"></a>
## `f.current_font`

```py
f.current_font() -> 'Font'
```

Return the font that text is set in now.

It works for the built-in font too.

**Returns.** A Font. Ask it font.family(), font.style(), font.variations() (axis tag to (minimum, default, maximum); empty if the font is not variable), font.features() (a sorted list of OpenType tags) and font.contains(text) (True when every character has a glyph).

```py
import funground as f

print(f.current_font().contains("e"))    # True when the font has an "e"
```

See also: [`text_font`](#fn-text_font), [`load_font`](#fn-load_font), [`system_font`](#fn-system_font).

<a id="fn-text_size"></a>
## `f.text_size`

```py
f.text_size(size: 'float') -> 'None'
```

Set the size of text.

The size is an em of that many pixels, as in CSS. Capital letters come out about three-quarters of it. The start is 20. The choice is saved by push() and brought back by pop().

| Argument | Meaning |
|---|---|
| `size` | the size in pixels, any number above 0. A fraction is kept, so 20.5 is a little bigger than 20. |

**Raises.**

- `ValueError`: size is 0 or less.
- `TypeError`: size is not a number.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
f.text_size(48)
f.text("Big", 40, 100)
```

See also: [`text`](#fn-text), [`text_width`](#fn-text_width), [`text_font`](#fn-text_font), [`text_leading`](#fn-text_leading).

<a id="fn-text_style"></a>
## `f.text_style`

```py
f.text_style(style: 'CONSTANTS.STYLE') -> 'None'
```

Choose one of the four styles of the built-in font.

It is ignored once you have chosen a font with text_font(), but remembered for when you go back to the built-in one.

| Argument | Meaning |
|---|---|
| `style` | "normal" (the default), "bold", "italic" or "bold_italic". |

**The words for `style`.**

| Word | What it does |
|---|---|
| `"normal"` | Upright letters of the usual weight. The default. |
| `"bold"` | Thicker, heavier letters, for emphasis and headlines. |
| `"italic"` | Letters slanted to the right (the built-in font's oblique). |
| `"bold_italic"` | Bold and slanted. |

**Raises.**

- `ValueError`: the style is not one of those words.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
f.text_size(48)
f.text_style("bold")
f.text("Bold", 40, 100)
```

See also: [`text_font`](#fn-text_font), [`text_size`](#fn-text_size).

<a id="fn-text_tracking"></a>
## `f.text_tracking`

```py
f.text_tracking(pixels: 'float') -> 'None'
```

Add space after every letter.

The space is added after the last letter too. It changes text_width(), alignment, text_box() and text_path(). The start is 0. The choice is saved by push() and brought back by pop().

| Argument | Meaning |
|---|---|
| `pixels` | the extra space in pixels. A negative number tightens the text. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
f.text_size(48)
f.text_tracking(10)    # extra space between letters
f.text("Spaced", 40, 100)
```

See also: [`text_width`](#fn-text_width), [`text_size`](#fn-text_size).

<a id="fn-text_fallback"></a>
## `f.text_fallback`

```py
f.text_fallback(*fonts: 'Font | str') -> 'None'
```

Choose fonts to use for letters that the current font does not have.

They are tried before funground's built-in fallbacks (emoji, symbols and Devanagari). Emoji are drawn in one colour, the fill. Part of the drawing state, so push() and pop() keep it.

| Argument | Meaning |
|---|---|
| `fonts` | fonts from load_font() or system_font(). Give none to use only the built-in fallbacks. Give None on its own to turn fallback off, so a missing letter is an empty box. |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
f.text_size(48)
f.text_fallback(f.system_font("Arial"))    # used for letters the main font lacks
f.text("Hello", 40, 100)
```

See also: [`system_font`](#fn-system_font), [`load_font`](#fn-load_font), [`text_font`](#fn-text_font).

<a id="fn-system_font"></a>
## `f.system_font`

```py
f.system_font(name: 'str') -> 'Font'
```

Find a font installed on this computer.

A sketch that uses it can look different on another computer. Font collections (.ttc files) are read too.

| Argument | Meaning |
|---|---|
| `name` | the family name, such as "Arial" (capitals do not matter; the Regular face is used when there are several), or a family with a style, such as "Nirmala UI Bold". |

**Returns.** A Font, for text_font() or text_fallback().

**Raises.**

- `FileNotFoundError`: no installed font has that name.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
f.text_size(48)
f.text_font(f.system_font("Arial"))
f.text("Hello", 40, 100)
```

See also: [`load_font`](#fn-load_font), [`text_font`](#fn-text_font), [`text_fallback`](#fn-text_fallback).

<a id="fn-text_features"></a>
## `f.text_features`

```py
f.text_features(**features: 'bool') -> 'None'
```

Turn OpenType features of the font on or off.

Calls add to each other. With no arguments it goes back to the font's defaults.

| Argument | Meaning |
|---|---|
| `features` | each name is a four-letter feature tag, and each value is True or False. For example liga=False turns ligatures off. |

**Raises.**

- `TypeError`: a value is not True or False.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
f.text_size(48)
f.text_features(liga=False)    # no joined letters such as "fi"
f.text("fine office", 40, 100)
```

See also: [`font_variations`](#fn-font_variations), [`current_font`](#fn-current_font).

<a id="fn-font_variations"></a>
## `f.font_variations`

```py
f.font_variations(**axes: 'float') -> 'None'
```

Set the axes of a variable font.

An axis that the font does not have is ignored, so it is harmless with an ordinary font. With no arguments it goes back to the font's defaults.

| Argument | Meaning |
|---|---|
| `axes` | each name is an axis tag, and each value is a number. For example wght=700 is bold. |

**Raises.**

- `TypeError`: a value is not a number.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
f.text_size(48)
f.font_variations(wght=700)    # needs a font that can vary its weight
f.text("Weight", 40, 100)
```

See also: [`text_features`](#fn-text_features), [`current_font`](#fn-current_font).

<a id="fn-text_width"></a>
## `f.text_width`

```py
f.text_width(message: 'object') -> 'float'
```

Return how wide some text will be, in pixels.

It is measured at the current text size and font, and it is the exact distance text() advances. Use it to centre or right-align text. Soft hyphens (U+00AD) have no width.

| Argument | Meaning |
|---|---|
| `message` | what to measure. Any value works, or a FormattedString. |

**Returns.** The width in pixels.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
msg = "Hello"
f.text(msg, (f.width - f.text_width(msg)) / 2, 100)    # centred by hand
```

See also: [`text`](#fn-text), [`text_size`](#fn-text_size), [`text_align`](#fn-text_align).

<a id="fn-fit_text_size"></a>
## `f.fit_text_size`

```py
f.fit_text_size(message: 'object', width: 'float', height: 'float | None' = None) -> 'float'
```

Return the text size at which a message is exactly as wide as you want.

It sets the message in the current font, style, features, variations and tracking, and finds the size that makes its widest line `width` pixels wide. With a `height`, it finds the largest size that also keeps all the lines, spaced by the current leading, inside that height. The answer is correct to 0.01 of a pixel. Tracking is a fixed space in pixels, so it does not grow with the size: it is allowed for. Use the answer in text_size() before you draw. The answer is a fraction, and text_size() keeps it, so the text fits to within half a pixel.

| Argument | Meaning |
|---|---|
| `message` | the text to fit. A message of several lines is fitted by its widest line. A FormattedString is not allowed yet. |
| `width` | how wide the widest line should be, in pixels, above 0. |
| `height` | the most the lines may take up, in pixels, above 0. Leave it out to fit the width only. |

**Returns.** The text size in pixels, as a number with a fraction.

**Raises.**

- `ValueError`: the width or height is not above 0, the text is empty, or no size fits.
- `TypeError`: the message is a FormattedString, or the width or height is not a number.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
headline = "SPRING FAIR"
f.text_size(f.fit_text_size(headline, f.width - 80))
f.text(headline, 40, 100)
```

See also: [`text_width`](#fn-text_width), [`text_size`](#fn-text_size), [`text_tracking`](#fn-text_tracking), [`text_leading`](#fn-text_leading).

<a id="fn-text_on_path"></a>
## `f.text_on_path`

```py
f.text_on_path(message: 'object', path: 'PathBuilder', offset: 'float' = 0) -> 'str'
```

Draw text along a path, and return the part that did not fit.

The text is set in the current font, style, size, tracking and features, with the current fill, so ligatures and kerning are kept. Each letter stands with its middle on the path, turned to face the way the path goes there. On a path drawn from left to right, the text reads from left to right. A circle from path().circle() runs clockwise, so its text stands on the outside. For text on the inside, use a path that runs the other way, such as the circle flipped with .scale(-1, 1).translate(2 * x, 0).

text_align() works along the path. "left" starts the text at the start of the path, "center" puts the middle of the text at the middle of the path, and "right" ends the text at the end. The second value says which part of the letters touches the path. With the default, "top", the letters hang below the path. Use "baseline" to stand them on it. A circle starts at its right-hand side, so to put the middle of the text at the top, use "center" and an offset of 0.785 times the diameter.

A closed path, such as a circle, carries on past its end, so text can start anywhere on it. On any path, letters that would pass the end are not drawn. If the path has more than one part, only the first part is used. Letters that join their neighbours, as in Arabic, are set one by one and do not join. In a PDF or SVG file each letter is live text.

| Argument | Meaning |
|---|---|
| `message` | what to write, on one line. Any value works: str() is applied. |
| `path` | a path made with path(), such as path().circle(x, y, d) or a curve made with curve_to(). |
| `offset` | how far to move the text along the path, in pixels, after text_align() has placed it. The default is 0. A negative number moves it back. |

**Returns.** The text that did not fit, as a string. It is "" when everything fitted.

**Raises.**

- `ValueError`: the path has no length, the message has a new line in it, or the offset is nan or infinity.
- `TypeError`: path is not a path, the message is a FormattedString, or the offset is not a number.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
f.text_size(24)
f.text_align("center", "baseline")
wave = f.path().move_to(40, 200).curve_to(140, 100, 240, 300, 340, 200)
f.text_on_path("Follow the wave", wave)
```

See also: [`text`](#fn-text), [`text_path`](#fn-text_path), [`text_align`](#fn-text_align), [`text_width`](#fn-text_width), [`path`](paths_and_clipping.md#fn-path).

<a id="fn-text_font"></a>
## `f.text_font`

```py
f.text_font(font: 'Font | str | None', size: 'float | None' = None) -> 'None'
```

Choose the font for the text you draw after this.

The choice is saved by push() and brought back by pop(). A path or a web address is loaded first, as load_font() does.

| Argument | Meaning |
|---|---|
| `font` | a font from load_font() or system_font(), a path to a font file, the address of one (it starts with http:// or https://), or None for the built-in family. |
| `size` | a text size to set at the same time. The default None keeps the size. |

**Raises.**

- `TypeError`: font is not a Font, a path, an address or None.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
f.text_font(f.load_font("DejaVuSans.ttf"), 40)    # a font file next to your sketch
f.text("Hello", 40, 100)
f.text_font(None)    # back to the standard font
```

See also: [`load_font`](#fn-load_font), [`system_font`](#fn-system_font), [`text_size`](#fn-text_size), [`text_style`](#fn-text_style).

<a id="fn-load_font"></a>
## `f.load_font`

```py
f.load_font(path: 'str', face: 'int | str' = 0, *, provider: 'CONSTANTS.PROVIDERS | None' = None, weight: 'float | None' = None, italic: 'bool' = False) -> 'Font'
```

Load a font from a file, a web address, or a family name.

Pass the result to text_font(), text_fallback() and so on. A relative path is looked for next to your sketch file first, then in the current folder. A web address (it starts with http:// or https://) is downloaded the first time. The copy is kept in a fonts folder beside your sketch, with a small file called sources.json that says where it came from, so the next run works without the internet. An address on github.com is read from raw.githubusercontent.com. With provider=f.CONSTANTS.PROVIDERS.GOOGLE_FONTS the first argument is a family name, such as "Lora", and weight and italic choose the file. If the font is a variable font and you give a weight, the text starts at that weight; f.font_variations() can still change it.

| Argument | Meaning |
|---|---|
| `path` | a .ttf or .otf font file, or a .ttc collection, or the address of one. With a provider: the family name. |
| `face` | for a .ttc collection, which font to use: its number (0 is the first) or its style as a word, such as "Bold". The default is 0. |
| `provider` | None (the default) means path is a file or an address. f.CONSTANTS.PROVIDERS.GOOGLE_FONTS finds the family called path in Google Fonts. |
| `weight` | with a provider, how heavy the letters are, from 1 to 1000. 400 is normal and 700 is bold. The default None asks for normal. |
| `italic` | with a provider, True for the slanted font of the family. The default is False. |

**Returns.** A Font. Ask it font.family(), font.style(), font.variations(), font.features() and font.contains(text).

**Raises.**

- `FileNotFoundError`: the file is not found in either place, the address answers 404, or Google Fonts has no family with that name.
- `ConnectionError`: the font could not be downloaded. Run the sketch once while online; after that funground uses the copy.
- `ValueError`: the file is not a font funground can read, or it is a WOFF2 file (use the .ttf version).
- `TypeError`: weight or italic was given without a provider.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
mono = f.load_font("DejaVuSans.ttf")    # a font file next to your sketch
f.text_font(mono, 40)
f.text("Hello", 40, 100)
```

See also: [`text_font`](#fn-text_font), [`system_font`](#fn-system_font), [`current_font`](#fn-current_font), [`font_variations`](#fn-font_variations).
