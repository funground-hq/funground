# 6. Text

```python
import funground as f


def setup():
    f.size(640, 400)


def draw():
    f.background("white")
    f.fill("black")
    f.text_size(40)
    message = "Hello, funground!"
    x = (f.width - f.text_width(message)) / 2      # centred
    f.text(message, x, 60)
    f.text_size(18)
    f.text(f"frame {f.frame_count}", 40, 240, color="tomato")


f.run()
```

![Text](../gallery/images/text-01_text.png)

| Function | What it does |
|---|---|
| `f.text(message, x, y)` | Draws `message` with its **top-left** corner at `(x, y)`. Numbers and other values are turned into text. |
| `f.text(..., color=...)` | A colour for this text only; otherwise the fill colour is used (or the stroke if there is no fill). |
| `f.text_size(n)` | The size of later text, in pixels. A fraction such as `20.5` is kept. |
| `f.text_width(message)` | How wide `message` will be at the current size — use it to centre or right-align text. |

funground draws text with its own built-in font (DejaVu Sans), so text looks the same on every
computer. Letters from many alphabets work, including Greek and Cyrillic.

## Lining text up

`f.text_align()` says which point of the text your `(x, y)` is. The first word is `"left"`,
`"center"` or `"right"`; the second is `"top"`, `"center"`, `"baseline"` or `"bottom"`. The
default is left and top, so without `text_align` the `(x, y)` is the top-left corner.

```python
import funground as f


def setup():
    f.size(640, 200)


def draw():
    f.background("white")
    f.fill("black")
    f.text_size(36)
    f.text_align("center", "center")
    f.text(f"frame {f.frame_count}", f.width / 2, f.height / 2)   # stays centred as it changes


f.run()
```

![Aligning text](../gallery/images/text-02_align.png)

| Function | What it does |
|---|---|
| `f.text_align(horizontal, vertical)` | Which point of the text `(x, y)` is. Leave out `vertical` to keep the current one. |
| `f.text_ascent()` | How far letters reach above the **baseline**, the line letters sit on. |
| `f.text_descent()` | How far letters such as g and y hang below the baseline. |

The alignment is part of the drawing state, so `with f.saved_state():` restores it.

### Words from a list: `f.CONSTANTS`

> **Since 0.2.** In Play now; on your computer with funground 0.2.

The words `"center"`, `"baseline"` and the rest can be written from a list, so your editor suggests them and
underlines a word that does not exist. `f.CONSTANTS` holds the lists in groups named after what they choose.
For `text_align` the group is `ALIGN`.

```python
import funground as f


def setup():
    f.size(640, 200)


def draw():
    f.background("white")
    f.fill("black")
    f.text_size(36)
    f.text_align(f.CONSTANTS.ALIGN.CENTER, f.CONSTANTS.ALIGN.CENTER)   # the same as ("center", "center")
    f.text("Centred", f.width / 2, f.height / 2)


f.run()
```

`f.CONSTANTS.ALIGN.CENTER` is the word `"center"`, so both ways do the same, and strings always work. Other groups
include `BLEND` (for `blend_mode`), `MODE` (for `rect_mode`), `STYLE`, `CAP`, `JOIN`, `FILTER`, `WAVE` and `PAGE`.
After `from funground import *` write `CONSTANTS.ALIGN.CENTER`. A variable of your own with the name `CONSTANTS` would hide it.
The lists cannot be changed, and a misspelt group or word stops with "Did you mean ...?".
The [reference](../reference/api/names_for_colours_and_options.md#const-CONSTANTS) lists every group.

## Several lines and text boxes

A `"\n"` inside the message starts a new line. `f.text_leading(n)` sets the distance from one
line to the next; `f.text_leading(None)` goes back to the automatic 1.25 × the text size.

For longer text, `f.text_box(message, x, y, width, height)` wraps the words inside a box. It
**returns the text that did not fit**, so you can pour the rest into another box, the way
DrawBot's `textBox()` works:

```py
rest = f.text_box(story, 40, 140, 260, 220)     # first column
rest = f.text_box(rest, 340, 140, 260, 220)     # the rest carries on here
```

`f.text_align()` works inside the box: `"center"` centres each line in the box's width, and
`"bottom"` sits the text on the box's bottom edge. `"justify"` stretches every line to
the box's width: see "Justified text and soft hyphens" below.

![Text in boxes and columns](../gallery/images/text-03_text_box.png)

| Function | What it does |
|---|---|
| `f.text_leading(n)` | Distance between lines, in pixels. `None` means automatic. |
| `f.text_box(message, x, y, width, height)` | Wraps `message` inside the box and returns what did not fit. Leave out `height` for a box that grows downwards. |

## Fonts and styles

Every example so far has used funground's built-in font, DejaVu Sans, which is why text looks
the same on every computer. `f.text_style(style)` picks one of its four real styles: `"normal"`
(the default), `"bold"`, `"italic"`, or `"bold_italic"`.

If you want a font of your own, `f.load_font(path)` reads a `.ttf` or `.otf` file from disk and
gives you back a font. A relative path is looked for next to your sketch file first, then in the
current folder. `f.text_font(font)` switches later text to use it; `f.text_font(None)` goes back
to the built-in family, remembering whichever style you last chose with `f.text_style()`. While a
loaded font is in use, `f.text_style()` has no effect — load the bold or italic file itself
instead, the way you would with any font on your computer.

Loading a font does not use it. If you load a font and draw text but never call `f.text_font()`, funground
prints "Lora was loaded but never chosen: add f.text_font(...) to use it" when the sketch ends.

```python
import funground as f


def setup():
    f.size(640, 200)


def draw():
    f.background("white")
    f.fill("black")
    f.text_size(28)
    f.text_style("bold")
    f.text("Bold, built in", 30, 30)
    f.text_style("italic")
    f.text("Italic, built in", 30, 80)
    f.text_style("normal")               # back to the default built-in style
    f.text("Normal again", 30, 130)


f.run()
```

Loading a font of your own looks like this:

```py
mono = f.load_font("fonts/DejaVuSansMono.ttf")
f.text_font(mono)
f.text("Now in a loaded font", 30, 30)
f.text_font(None)                        # back to the built-in family
```

`f.text_font(font, size=n)` sets the text size at the same time, so you don't need a separate
call to `f.text_size()`.

![Fonts and styles](../gallery/images/text-04_fonts.png)

| Function | What it does |
|---|---|
| `f.text_style(style)` | Choose one of the built-in family's four styles. |
| `f.load_font(path)` | Load a font file; pass the result to `f.text_font()`. |
| `f.text_font(font, size=None)` | Use a loaded font (or a path, or `None` for the built-in family) for later text. |

The font and the style are part of the drawing state, so `with f.saved_state():` restores them,
exactly like `f.fill()` or `f.text_size()`.

When you save a PDF, its text is real text: you can select it, search it and copy it in a PDF
viewer. The PDF carries the letters of each font it uses, so it looks the same on any computer.
Some fonts say they must not be put inside a file. Text in such a font is saved as letter shapes,
so it looks right but cannot be selected. SVG files always save text as letter shapes.

## Fonts from the web

> **Since 0.2.** In Play now; on your computer with funground 0.2.

You do not have to download a font file by hand. Give `f.load_font()` the address of the file, where you
would give a path. An address starts with `https://`.

```py
lora = f.load_font("https://raw.githubusercontent.com/google/fonts/main/ofl/lora/Lora%5Bwght%5D.ttf")
f.text_font(lora, 40)
f.text("Letters from far away", 30, 30)
```

The first time, funground downloads the file. It keeps a copy in a folder called `fonts`, next to your
sketch, and a small file there, `sources.json`, says where each font came from. The next time you run the
sketch, funground uses the copy and does not need the internet. Share the `fonts` folder with the sketch,
and keep the font's licence file in it. Most fonts on Google Fonts use the Open Font License, which lets you do that.

On GitHub you can open a font file, copy the address from the browser's address bar and use it as it is.
funground reads it from the right place for you.

To find a family by its name, give a provider. `f.CONSTANTS.PROVIDERS.GOOGLE_FONTS` looks in the Google
Fonts collection. `weight` is how heavy the letters are (400 is normal, 700 is bold) and `italic=True` asks for
the slanted font:

```py
bold = f.load_font("Lora", provider=f.CONSTANTS.PROVIDERS.GOOGLE_FONTS, weight=700)
slanted = f.load_font("Lora", provider=f.CONSTANTS.PROVIDERS.GOOGLE_FONTS, italic=True)
```

Lora is a variable font, so `weight=700` makes the text start at weight 700. `f.font_variations(wght=500)`
still changes it.

Some things to know:

- The first run needs the internet. If there is none, funground says so and tells you to run the sketch once
  while you are online.
- `.ttf`, `.otf` and `.woff` files work. A `.woff2` file does not. Look for the `.ttf` version of the font.
- In Play the copy is kept with your other files, and the website of the font must allow Play to download it.
  If it does not, download the file yourself and use Add file.
- `f.keep()` writes the address of each web font into the record of the kept sketch.

The gallery example `text-14` sets a headline this way.

## Spacing, ligatures and variable fonts

`f.text_tracking(pixels)` adds space after every letter. A negative number pulls the letters
together. It is part of the text, so `f.text_width()`, `f.text_align()` and `f.text_box()` all
count it. The last letter gets the space too.

```python
import funground as f


def setup():
    f.size(640, 240)


def draw():
    f.background("white")
    f.fill("black")
    f.text_size(32)
    for i, tracking in enumerate([-2, 0, 6, 14]):
        f.text_tracking(tracking)
        f.text("Spacing", 30, 20 + i * 50)
    f.text_tracking(0)                      # back to normal
    f.text_features(liga=False)             # no ligatures
    f.text("office", 330, 20)
    f.text_features()                       # the font's own choices again
    f.text("office", 330, 70)


f.run()
```

Fonts have extra skills called OpenType features. Each has a four-letter name.
`f.text_features(liga=False)` turns the `liga` feature off. It joins letters such as f, f and i
into one shape. `True` turns a feature on. Each call adds to the ones you set before, and
`f.text_features()` with nothing in the brackets goes back to the font's own choices. DejaVu Sans
has `liga`, `salt` (alternate letters), `dlig`, `hlig`, `case` and a few more. A feature that
the font lacks does nothing.

A variable font has axes you can slide, like weight. `f.font_variations(wght=700)` sets the
`wght` axis. The letters and their spacing both change. An axis the font does not have is
ignored, and so is `f.font_variations()` on a font that is not variable (the built-in font is not),
so it is safe to leave in. With no arguments it goes back to the font's defaults.

```py
font = f.load_font("fonts/MyVariableFont.ttf")      # a variable font of your own
f.text_font(font, 48)
f.font_variations(wght=300)
f.text("Light", 30, 30)
f.font_variations(wght=800, wdth=75)                # two axes at once
f.text("Heavy and narrow", 30, 100)
```

All three settings are part of the drawing state, so `with f.saved_state():` restores them.
They also change `f.text_path()`, and a picture from `f.create_graphics()` has its own.

![Spacing and ligatures](../gallery/images/text-06_tracking_and_features.png)

| Function | What it does |
|---|---|
| `f.text_tracking(pixels)` | Add this much space after every letter; negative tightens. Default 0. |
| `f.text_features(**features)` | Turn OpenType features on or off by name, like `liga=False`. No arguments: the font's defaults. |
| `f.font_variations(**axes)` | Set a variable font's axes by name, like `wght=700`. No arguments: the font's defaults. |

## Mixed styles in one text

Sometimes one line needs more than one look: a bold word, a red word, a big word. A
`f.FormattedString()` holds the text in runs. Each `append()` adds a run, and it can have its own
`size`, `style`, `color`, `font`, `tracking`, `features` and `variations`. A setting you leave
out is not remembered. It follows the drawing state at the moment you draw the text.

```py
import funground as f

line = f.FormattedString()
line.append("Plain, ")
line.append("bold red", style="bold", color="red")
line.append(" and ")
line.append("BIG", size=48)
line.append(" in one line.")


def setup():
    f.size(640, 160)


def draw():
    f.background("white")
    f.fill("black")
    f.text_size(22)                 # the plain runs use this size and colour
    f.text(line, 20, 30)
    f.text_box(line + " It wraps across the runs too.", 20, 90, 300, 60)


f.run()
```

`append()` gives the same FormattedString back, so you can chain calls. `str(line)` is the plain
text, `len(line)` is its length, and `line + other` joins two. A colour is read in the colour mode
at the moment of `append()`.

`f.text(fs, x, y)` and `f.text_box(fs, x, y, w, h)` work like they do for a string, with the
current `f.text_align()` and `f.text_leading()`. The runs on a line sit on one baseline. A line is
as tall as its tallest run: with the automatic leading, that is 1.25 times the largest size on the
line. A `"\n"` in any run starts a new line, and `f.text_box()` breaks lines at spaces, even from
one run to the next, measuring each run with its own settings.

`f.text_box()` returns what did not fit as a FormattedString, and its runs keep their settings,
so the next box carries on in the same styles. `f.text_width(fs)` and `f.text_path(fs, x, y)`
take one too, and so does a picture from `f.create_graphics()`. A plain string works everywhere
as before.

![Mixed styles in one text](../gallery/images/text-07_formatted.png)

| Function | What it does |
|---|---|
| `f.FormattedString()` | An empty formatted text. |
| `fs.append(text, font=None, size=None, style=None, color=None, tracking=None, features=None, variations=None)` | Add a run with the settings you give. Returns `fs`. `features` and `variations` are dicts, like `{"liga": False}`. |
| `str(fs)`, `len(fs)`, `fs + other` | The plain text, its length, and two joined. |

## A headline that fills its width

A poster headline looks best when it fills the page from edge to edge. You could guess a size, run
the sketch, and guess again. `f.fit_text_size(message, width)` does the guessing for you. It gives
back the text size that makes `message` exactly `width` pixels wide, in the font, style and
tracking you have set now.

```python
import funground as f


def setup():
    f.size(640, 320)


def draw():
    f.background("ivory")
    f.fill("navy")
    f.text_style("bold")
    width = f.width - 80                        # 40 pixels of margin on each side

    f.text_size(f.fit_text_size("SPRING FAIR", width))
    f.text("SPRING FAIR", 40, 30)

    f.text_size(f.fit_text_size("MELA", width, 90))     # also at most 90 pixels tall
    f.text("MELA", 40, 190)


f.run()
```

The first line is as wide as the margins allow. The second word is short, so at that width it
would be far too tall. With a third number, `f.fit_text_size("MELA", width, 90)` returns the
biggest size that is within the width **and** within the height. Whichever limit is reached first
wins. With several lines of text (a `"\n"` in the message), the height counts all the lines, using the
current `f.text_leading()`.

Set the font, the style and the tracking **before** you ask. A bold word is wider than the same
word in normal style, so it needs a smaller size to fill the same width. `f.fit_text_size()` only
measures. It changes nothing, so you set the size yourself with `f.text_size()`.

The answer is usually not a whole number, such as `143.7`. That is fine. `f.text_size(143.7)` keeps
the fraction, so the text fits to within half a pixel. Fractions are also why a word that grows a
little every frame moves smoothly and does not jump.

An empty message, or a message that cannot fit at any size, is a `ValueError`. A `FormattedString`
cannot be fitted yet, because each of its runs has a size of its own.

![A headline that fills its width](../gallery/images/text-11_fitted_headline.png)

The gallery has a whole poster built this way: [A headline that fills its width](../gallery/README.md#text).

| Function | What it does |
|---|---|
| `f.fit_text_size(message, width, height=None)` | The text size that makes `message` `width` pixels wide. With `height`, the biggest size that also fits that height. |

## Justified text and soft hyphens

In **justified** text, every line is as wide as the box. The left and the right edge are both
straight, like a newspaper column. Switch it on with `f.text_align("justify")` and use
`f.text_box()`. funground makes the spaces between the words a little wider on each line. It never
changes the letters.

```python
import funground as f

SOFT = "­"                               # an invisible "you may break here" mark
STORY = (
    "A poster is read from across a room. Its words must be easy to find.\n"
    "An ex|traor|di|nary amount of care goes into a para|graph: the space "
    "be|tween the words and the length of the lines."
).replace("|", SOFT)


def setup():
    f.size(640, 230)


def draw():
    f.background("ivory")
    f.no_fill()
    f.stroke("lightgray")
    f.rect(40, 40, 260, 150)                  # the edges of the two columns
    f.rect(340, 40, 260, 150)
    f.no_stroke()
    f.fill("black")
    f.text_size(18)

    f.text_align("justify")
    rest = f.text_box(STORY, 40, 40, 260, 150)         # left column
    f.text_box(rest, 340, 40, 260, 150)                # what did not fit goes here


f.run()
```

Two kinds of line are **not** stretched. The last line of a paragraph stays on the left, because
nothing comes after it to line up with. A line with one word on it stays on the left too, because
it has no space to widen. A `"\n"` ends a paragraph. `f.text()` has no box to fill, so `"justify"`
there is the same as `"left"`.

Justified lines can have big gaps when a long word does not fit and moves to the next line. A
**soft hyphen** helps. It is a letter you cannot see, written `"­"` in Python. It says that a
word **may** break here. When a word is too long for the rest of the line, `f.text_box()` breaks it
at the last soft hyphen that fits and draws a hyphen `-` there. Where no line breaks, the soft
hyphen draws nothing and takes no room, and `f.text_width()` ignores it.

The example above writes `|` in the story to make it easy to read, then swaps each `|` for a soft
hyphen. You can do the same, or type `­` straight into your strings.

When should you use soft hyphens? Add them to long words in narrow, justified columns. Leave them
out of headlines and of wide columns, where there is room. Break a word only where it sounds right:
`co-op-er-a-tion`, not `coo-peration`. A PDF copies a hyphenated word back as one word, with no
hyphen in it.

![Justified columns with hyphens](../gallery/images/text-12_justified_columns.png)

The gallery has two full columns: [Justified columns with hyphens](../gallery/README.md#text).

| Function | What it does |
|---|---|
| `f.text_align("justify")` | In `f.text_box()`, stretch each line to the box's width, except the last line of a paragraph and lines of one word. |
| `"­"` (soft hyphen) | Inside a word: a place where `f.text_box()` may break it. |

## Type on a path

`f.text_on_path(message, path, offset=0)` sets text along a path. Each letter stands on the path and
turns to face the way the path goes. Make the path with `f.path()`, like the paths in chapter 9.

```python
import funground as f


def setup():
    f.size(640, 320)


def draw():
    f.background("ivory")
    f.fill("navy")
    f.text_size(26)
    f.text_style("bold")
    f.text_align("center", "baseline")      # the middle of the text; letters stand on the path

    ring = f.path().circle(170, 160, 220)               # 220 pixels across
    f.text_on_path("ROUND AND ROUND AND ROUND", ring, offset=0.785 * 220)   # middle at the top

    f.fill("tomato")
    f.text_align("left", "baseline")
    wave = f.path().move_to(340, 200).curve_to(400, 80, 480, 320, 600, 150)
    rest = f.text_on_path("Up and down and along the wave", wave)
    f.fill("black")
    f.text_size(16)
    f.text_align("left", "top")
    f.text("left over: " + rest, 340, 260)


f.run()
```

**Where the text starts.** `f.text_align()` works along the path. `"left"` starts the text at the
start of the path. `"center"` puts the middle of the text at the middle of the path. `"right"` ends
it at the end of the path. `offset` then moves the text further along the path, or back if it is
negative. A circle starts at its right-hand side and runs clockwise. So on a circle, centred text
with an `offset` of `0.785` times the width of the circle puts the middle of the text at the top.

**Which side the letters are on.** The second word of `f.text_align()` decides how the letters
touch the path. The default, `"top"`, hangs the letters below the path, like washing on a line.
`"baseline"` stands them **on** the path. This is what you want for a headline on a curve.

**Inside or outside a ring.** Letters stand on the left of the way the path goes. A circle from
`f.path().circle()` runs clockwise, so the text stands on the outside. To put text inside a ring,
use a circle that runs the other way. Flip it with `.scale(-1, 1)` and move it back with
`.translate()`:

```py
x, y, size = 170, 160, 220                       # the centre and the width of the ring
inside = f.path().circle(x, y, size).scale(-1, 1).translate(2 * x, 0)
f.text_on_path("INSIDE THE RING", inside)
```

The words still read from left to right. The gallery's stamp uses this for the words at the
bottom, so they are the right way up.

**When the text is too long.** A letter is drawn only if all of it lies on the path. On an open
path, the first letter that goes past the end, and every letter after it, is not drawn.
`f.text_on_path()` **returns** those letters as a string, the way `f.text_box()` does. It is `""`
when everything fitted. On a closed path, such as a circle, the text stops before it would meet its
own start.

Some things to know. The text is one line, so a `"\n"` is an error. A `FormattedString` does not
work yet. Letters are placed one by one, so scripts whose letters join, such as Arabic, are not
joined. In a PDF or SVG file each letter is real text.

![Type on a path](../gallery/images/text-13_text_on_a_path.png)

The gallery has a stamp and a wave: [Type on a path](../gallery/README.md#text).

| Function | What it does |
|---|---|
| `f.text_on_path(message, path, offset=0)` | Draws `message` along `path` and returns the text that did not fit. `offset` moves it along the path. |

## Letters as shapes

`f.text_path(message, x, y)` gives you the outlines of the letters as a path. It sets the text
exactly as `f.text()` would: the same font, style, size, alignment and lines. But it draws nothing.
You get a shape, and you choose what to do with it.

```py
import funground as f


def setup():
    f.size(400, 200)


def draw():
    f.background("white")
    f.text_style("bold")
    f.text_size(100)
    f.text_align("center", "center")
    word = f.text_path("CUT", 200, 100)

    panel = f.path().rect(20, 20, 360, 160)
    f.fill("navy")
    f.draw_path(panel.difference(word))      # the letters are holes in the panel


f.run()
```

The path has no colour. You pick one when you draw it, and it can be a gradient. Because it is
a path, everything from chapter 9 works on it: `difference()`, `expand_stroke()`, `f.clip()` and
`translate()`. The path is not moved by `f.translate()` or `f.rotate()` until you draw it, like
any other path.

![Letters as shapes](../gallery/images/text-05_text_path.png)

| Function | What it does |
|---|---|
| `f.text_path(message, x, y)` | The outlines of `f.text(message, x, y)` as a new path. An empty message gives an empty path. |

## Text as points

`f.text_to_points(message, x, y, spacing=5)` walks along the outlines of the letters and gives you
a list of `(x, y)` points, one every `spacing` pixels. It follows `f.text_path()`, so the points
sit exactly on the letters you would see: the same font, style, size, alignment and lines. It draws
nothing. You decide what to draw at each point.

```py
import funground as f


def setup():
    f.size(400, 200)


def draw():
    f.background(20, 24, 40)
    f.text_style("bold")
    f.text_size(110)
    f.text_align("center", "center")
    f.no_stroke()
    f.fill("gold")
    for x, y in f.text_to_points("beads", 200, 100, 8):
        f.circle(x, y, 5)


f.run()
```

A smaller `spacing` gives more points. Each outline starts at its own first point, and the
distance is measured along curves too. The `spacing` must be above 0. An empty message gives `[]`.

![Words made of dots](../gallery/images/text-09_text_dots.png)

## Asking the font

`f.current_font()` gives you the font your text is set in now. It works for the built-in font and
for a font you loaded with `f.load_font()`. You can ask it questions. Asking never changes anything.

```py
import funground as f


def setup():
    f.size(400, 120)


def draw():
    f.background("white")
    font = f.current_font()
    f.fill("black")
    f.text_size(16)
    f.text(font.family() + ", " + font.style(), 20, 20)
    f.text("liga: " + str("liga" in font.features()), 20, 50)
    f.text("has an 'x': " + str(font.contains("x")), 20, 80)


f.run()
```

| Function | What it does |
|---|---|
| `f.text_to_points(message, x, y, spacing=5)` | A list of `(x, y)` points along the outlines of `f.text_path(message, x, y)`, one every `spacing` pixels. `spacing` must be above 0. An empty message gives `[]`. |
| `f.current_font()` | The font text is set in now, as a font object. |
| `font.family()` | The family name, like `"DejaVu Sans"`. |
| `font.style()` | The style name, like `"Bold"`. The built-in normal style is called `"Book"`. |
| `font.variations()` | The axes of a variable font: a dict of tag to `(minimum, default, maximum)`, like `{"wght": (100, 400, 900)}`. `{}` for a font that is not variable. |
| `font.features()` | The OpenType features the font has, as a sorted list of tags like `["kern", "liga"]`. |
| `font.contains(text)` | `True` when the font has a letter for every character of `text`. A space needs a glyph like any letter. A new line `"\n"` is ignored, because text turns it into a new line. Other control characters, like a tab, are checked. |

## Letters your font does not have

No font has every letter in the world. The built-in font has no emoji (some it has look thin), no
Hindi and no Chinese. When a letter is missing, a font usually draws an empty box.

funground does better. It looks for the missing letter in other fonts, and draws it from the first
font that has it. It does this by itself. You do not have to ask.

```python
import funground as f


def setup():
    f.size(420, 150)


def draw():
    f.background("white")
    f.fill("black")
    f.text_size(32)
    f.text("Hello \U0001F680", 20, 20)
    f.text("नमस्ते दुनिया", 20, 80)


f.run()
```

The words "Hello" and the spaces come from your font. The rocket comes from Noto Emoji. The
Hindi words come from Noto Sans Devanagari. Both fonts are part of funground. They sit on the same
line, at the same size, and stand on the same baseline. `f.text_width()`, `f.text_box()` and
`f.text_path()` all work with them.

Two things to know:

- **Emoji have one colour.** An emoji is drawn as a plain outline in the colour of your fill, like
  any other letter. Colour emoji are not drawn.
- **Emoji always come from the emoji font**, even when your font has the same emoji. So a line of
  emoji looks the same whatever font you use.

### Your own fallback fonts

Some letters are in no bundled font: Chinese, Japanese, Korean, Arabic with its many marks, and more.
Load a font that has them and give it to `f.text_fallback()`:

```py
japanese = f.load_font("NotoSansJP-Regular.otf")
f.text_fallback(japanese)
f.text("Hello, 日本語", 20, 20)
```

Your fonts are tried first, in the order you give them, then the built-in ones. A letter that no font has
is still drawn as an empty box. `f.text_fallback()` with no arguments forgets your fonts.
`f.text_fallback(None)` turns fallback off, so a missing letter is an empty box again. The setting is
part of the drawing state, so `f.push()` and `f.pop()` save and restore it.

### Fonts already on your computer

`f.system_font(name)` finds a font that is installed on your computer, by its family name. Capital
letters do not matter. If the family has several styles, it uses the Regular one.

```py
f.text_fallback(f.system_font("Microsoft YaHei"))
```

If there is no such font, it raises `FileNotFoundError` and says the name. Look in your Fonts folder
to see what you have. funground looks only when you ask. A sketch that uses `f.system_font()` can look
different on another computer, because the other computer may have different fonts.

### Telugu, Tamil, Bengali and other scripts

Hindi (Devanagari) is built in. For Telugu, Tamil, Bengali, Kannada and many more, use a font that
is already on your computer:

```py
f.text_fallback(f.system_font("Nirmala UI"))     # Windows
f.text("నమస్తే తెలుగు", 20, 20)
```

The family name depends on the computer:

| Computer | Try |
|---|---|
| Windows | `"Nirmala UI"`. It has Telugu, Tamil, Bengali, Kannada, Gujarati, Malayalam and more. |
| macOS | A name such as `"Kohinoor Telugu"` or `"Kohinoor Bangla"`. Check the exact name in Font Book. |
| Linux | Install the `fonts-noto` package, then use a name such as `"Noto Sans Telugu"`. |

Some of these fonts come as a collection (a `.ttc` file with several styles inside). `f.system_font()`
looks inside collections for you. To pick a style, add it to the name: `f.system_font("Nirmala UI Bold")`.
With `f.load_font()` on a collection file, say which one with `face`: `f.load_font("Nirmala.ttc", face="Bold")`.

Or download a free Noto font for your script from [fonts.google.com/noto](https://fonts.google.com/noto)
and load it: `f.text_fallback(f.load_font("NotoSansTelugu-Regular.ttf"))`. Put the file next to your sketch.

**Your sketch then needs that font on other computers.** A font from `f.system_font()` is only there
if the other computer has it too. A font you loaded from a file works anywhere, as long as the file
goes with your sketch. A PDF or SVG you save usually carries the letters it needs inside the file.

| Function | What it does |
|---|---|
| `f.text_fallback(*fonts)` | Fonts to try for letters the current font lacks, before the built-in ones. No arguments: only the built-in ones. `None`: no fallback. |
| `f.system_font(name)` | A font installed on this computer, found by family name, or by family and style (`"Nirmala UI Bold"`). Reads font collections too. `FileNotFoundError` if there is none. |

## See also

- Gallery: [Text](../gallery/README.md#text).
- Quick Reference: [3. Colours, fill, stroke and text](../reference/Quick_Reference.md#3-colours-fill-stroke-and-text).
- Saving text in PDF and SVG files is in [13. Saving your work](13_saving_your_work.md). A missing font is in [When something goes wrong](errors.md#a-file-is-not-found).

## Try it

1. Write your name in the middle of the canvas. Hint: `f.text_align("center", "center")`.
2. Pour a paragraph into two columns with two calls to `f.text_box()`. Pass what the first one returns to the second.
3. Make your name out of dots with `f.text_to_points()`. Change `spacing` to see what it does.
4. Fill the width of the canvas with your name using `f.fit_text_size()`. Then make it bold and fit it again.
5. Put a long sentence in a justified box. Add soft hyphens to the longest word and watch it break.
6. Set your name round a circle with `f.text_on_path()`. Move it to the top with `offset`.


**Look again — type is part of the composition.** Make a small title card with a heading and one supporting line. Create two versions: change the size, then change the alignment. Keep the words and colours fixed. Which version makes the heading easiest to find?

For more visual practice, see [Creative Practice Lesson 6: Type, words and hierarchy](../course/06_type_hierarchy.md).

**Next:** [7. Animation and time](07_animation_and_time.md)
