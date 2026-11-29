<a id="names-for-colours-and-options"></a>
# Names for colours and options

Part of the [API reference](../API.md).

<a id="const-COLORS"></a>
## `f.COLORS`

<p class="fg-since">Since 0.2.</p>

```py
f.COLORS.TOMATO  # "tomato"
```

Names for the named colours: ``f.COLORS.TOMATO`` is the word ``"tomato"``.

Write whichever you like: ``f.fill(f.COLORS.TOMATO)`` and ``f.fill("tomato")`` do the same. After
``from funground import *`` write ``COLORS.TOMATO``. The list is fixed: you cannot add to it or change
it. Every name is written in capitals, so the colour ``antiquewhite1`` is ``ANTIQUEWHITE1``.

There is one name for each of the 665 named colours. The name is the colour in capitals and its value is the colour name, so `f.COLORS.TOMATO == "tomato"`. The [named colours table](constants_and_reference_tables.md#named-colours) lists every colour with its hex value; write its name in capitals. Iterate it for all the names: `list(f.COLORS)`.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill(f.COLORS.TOMATO)
f.circle(200, 150, 160)
```

See also: [`fill`](fill_and_stroke.md#fn-fill), [`background`](colour.md#fn-background), [`stroke`](fill_and_stroke.md#fn-stroke), [`CONSTANTS`](#const-CONSTANTS).

<a id="const-CONSTANTS"></a>
## `f.CONSTANTS`

<p class="fg-since">Since 0.2.</p>

```py
f.CONSTANTS.ALIGN.CENTER  # "center"
```

Names for the words that choose an option, in groups, so an editor can list them and a typing slip is caught.

Each group is named after what it chooses: ``f.CONSTANTS.ALIGN.CENTER`` is the word ``"center"``. Write whichever
you like: ``f.text_align(f.CONSTANTS.ALIGN.CENTER)`` and ``f.text_align("center")`` do the same. After
``from funground import *`` write ``CONSTANTS.ALIGN.CENTER``.

The lists are fixed: you cannot add to them or change them. Iterate a group to get its words:
``list(f.CONSTANTS.BLEND)``. A group holds the words its functions accept.

There are 19 groups. Each is named after what it chooses and holds the words that choice accepts. Iterate a group for its words: `list(f.CONSTANTS.BLEND)`. Words can mean different things in different groups: `LEFT` is a text alignment, a key and a mouse button.

<a id="const-CONSTANTS-MODE"></a>
### `f.CONSTANTS.MODE`

How rect_mode(), ellipse_mode() and image_mode() read their numbers. image_mode() has no RADIUS. Used by: `rect_mode`, `ellipse_mode`, `image_mode`.

| Name | Word | What it does |
|---|---|---|
| `CORNER` | `"corner"` |  |
| `CORNERS` | `"corners"` |  |
| `CENTER` | `"center"` |  |
| `RADIUS` | `"radius"` |  |

<a id="const-CONSTANTS-ARC"></a>
### `f.CONSTANTS.ARC`

How arc() closes its shape. Used by: `arc`.

| Name | Word | What it does |
|---|---|---|
| `OPEN` | `"open"` |  |
| `CHORD` | `"chord"` |  |
| `PIE` | `"pie"` |  |

<a id="const-CONSTANTS-COLOR_MODE"></a>
### `f.CONSTANTS.COLOR_MODE`

The colour model for color_mode(). Used by: `color_mode`.

| Name | Word | What it does |
|---|---|---|
| `RGB` | `"rgb"` |  |
| `HSB` | `"hsb"` |  |
| `HSL` | `"hsl"` |  |

<a id="const-CONSTANTS-ALIGN"></a>
### `f.CONSTANTS.ALIGN`

Where text_align() puts the text: the first four across, TOP to BOTTOM up and down. Used by: `text_align`.

| Name | Word | What it does |
|---|---|---|
| `LEFT` | `"left"` | x is where the text starts; it runs to the right. The default. |
| `CENTER` | `"center"` | Across: x is the middle of the text. Up and down: y is halfway between the top and the bottom. |
| `RIGHT` | `"right"` | x is where the text ends. |
| `JUSTIFY` | `"justify"` | In text_box(), each line is stretched to the box's width by widening the spaces, except the last line of a paragraph and a line of one word. In text() the same as left. |
| `TOP` | `"top"` | y is the top of the text: the tallest letters' height (the font's ascent). The default. |
| `BASELINE` | `"baseline"` | y is the line the letters stand on; the tails of g, p and y hang below it. Lines of text in different sizes line up on their baselines. |
| `BOTTOM` | `"bottom"` | y is the bottom of the text: below the tails of g, p and y (the font's descent). |

<a id="const-CONSTANTS-STYLE"></a>
### `f.CONSTANTS.STYLE`

The text styles for text_style() and FormattedString.append(). Used by: `text_style`, `FormattedString.append`.

| Name | Word | What it does |
|---|---|---|
| `NORMAL` | `"normal"` | Upright letters of the usual weight. The default. |
| `BOLD` | `"bold"` | Thicker, heavier letters, for emphasis and headlines. |
| `ITALIC` | `"italic"` | Letters slanted to the right (the built-in font's oblique). |
| `BOLD_ITALIC` | `"bold_italic"` | Bold and slanted. |

<a id="const-CONSTANTS-CAP"></a>
### `f.CONSTANTS.CAP`

The ends of a line for stroke_cap(). Used by: `stroke_cap`, `PathBuilder.expand_stroke`.

| Name | Word | What it does |
|---|---|---|
| `ROUND` | `"round"` | Each end of a line is a half circle, so the line reaches half its width past its end points. The default. |
| `SQUARE` | `"square"` | Each end is squared off half the line's width past its end point. |
| `BUTT` | `"butt"` | Each end is cut off flat exactly at its end point. |

<a id="const-CONSTANTS-JOIN"></a>
### `f.CONSTANTS.JOIN`

The corners of a line for stroke_join(). Used by: `stroke_join`, `PathBuilder.expand_stroke`.

| Name | Word | What it does |
|---|---|---|
| `ROUND` | `"round"` | Corners are rounded. The default. |
| `MITER` | `"miter"` | Corners come to a sharp point. A very sharp corner is cut flat instead, so the point does not shoot far out. |
| `BEVEL` | `"bevel"` | Corners are cut off flat. |

<a id="const-CONSTANTS-CURSOR"></a>
### `f.CONSTANTS.CURSOR`

The mouse pointers for cursor(). Used by: `cursor`.

| Name | Word | What it does |
|---|---|---|
| `ARROW` | `"arrow"` | The usual pointer. The default. |
| `CROSS` | `"cross"` | A thin cross, for aiming at a point. |
| `HAND` | `"hand"` | A pointing hand, as over a link: something can be clicked. |
| `MOVE` | `"move"` | Four arrows: something can be dragged. |
| `TEXT` | `"text"` | The I-beam: text can be typed or selected. |
| `WAIT` | `"wait"` | The busy pointer (an hourglass or a spinning circle). |

<a id="const-CONSTANTS-BLEND"></a>
### `f.CONSTANTS.BLEND`

The blend modes for blend_mode(). Used by: `blend_mode`.

| Name | Word | What it does |
|---|---|---|
| `NORMAL` | `"normal"` | The new colour covers the old one (see-through only as far as its alpha or opacity() says). |
| `MULTIPLY` | `"multiply"` | Multiplies the colours, so the result is always darker: like overlapping inks or colour filters. White leaves the old colour unchanged; black gives black. |
| `SCREEN` | `"screen"` | The opposite of multiply: the result is always lighter, like two slide projectors on one screen. Black leaves the old colour unchanged; white gives white. |
| `OVERLAY` | `"overlay"` | Multiply where the old colour is dark, screen where it is light: more contrast, keeping the old picture's highlights and shadows. |
| `DARKEN` | `"darken"` | Keeps the darker of the two colours, channel by channel (red, green and blue separately). |
| `LIGHTEN` | `"lighten"` | Keeps the lighter of the two colours, channel by channel. |
| `ADD` | `"add"` | Adds the colours, so overlaps glow and turn white quickly: light added to light. |
| `DIFFERENCE` | `"difference"` | The difference between the colours: the same colours give black, white turns the old colour into its opposite (a negative). |
| `EXCLUSION` | `"exclusion"` | Like difference, with less contrast: white still inverts, mid-grey gives grey. |
| `DODGE` | `"dodge"` | Brightens the old colour by the new one; bright new colours burn out to white (color dodge). Black changes nothing. |
| `BURN` | `"burn"` | Darkens the old colour by the new one, with more contrast (color burn). White changes nothing. |
| `HARD_LIGHT` | `"hard_light"` | Multiply where the new colour is dark, screen where it is light: like a harsh spotlight of the new colour. |
| `SOFT_LIGHT` | `"soft_light"` | A gentler hard_light: like a soft, diffused light of the new colour. Mid-grey changes nothing. |
| `HUE` | `"hue"` | The new colour's hue with the old colour's saturation and lightness: recolours the old picture. |
| `SATURATION` | `"saturation"` | The new colour's saturation with the old colour's hue and lightness: makes the old picture more vivid or greyer. |
| `COLOR` | `"color"` | The new colour's hue and saturation with the old colour's lightness: tints the old picture while keeping its shading. |
| `LUMINOSITY` | `"luminosity"` | The new colour's lightness with the old colour's hue and saturation: the opposite of color. |

<a id="const-CONSTANTS-FILTER"></a>
### `f.CONSTANTS.FILTER`

The filters for filter() and apply_filter(). Used by: `filter`, `apply_filter`.

| Name | Word | What it does |
|---|---|---|
| `THRESHOLD` | `"threshold"` | Every pixel becomes black or white: white where its brightness is above the value (0 to 1, default 0.5). |
| `GRAY` | `"gray"` | Every pixel becomes the grey of its brightness: a black-and-white picture. |
| `OPAQUE` | `"opaque"` | Makes every pixel fully opaque, removing any see-through parts. |
| `INVERT` | `"invert"` | Every colour becomes its opposite, like a photographic negative: black and white swap, red becomes cyan. |
| `BLUR` | `"blur"` | Softens the picture; the value is the radius in pixels (default 1). Larger is blurrier. |
| `POSTERIZE` | `"posterize"` | Each colour channel keeps only that many levels (2 to 255, required), giving flat bands of colour like a screen print. |
| `ERODE` | `"erode"` | Each pixel takes the darkest colour around it: dark shapes grow, light ones shrink and thin lines of light vanish. |
| `DILATE` | `"dilate"` | Each pixel takes the lightest colour around it: light shapes grow, dark ones shrink. |
| `EDGES` | `"edges"` | The outlines: white where the brightness changes, black where it stays the same, like a line drawing of the picture. |

<a id="const-CONSTANTS-WAVE"></a>
### `f.CONSTANTS.WAVE`

The sound waves for tone(), note() and melody(). Used by: `sound.tone`, `sound.note`, `sound.melody`.

| Name | Word | What it does |
|---|---|---|
| `SINE` | `"sine"` | A pure, smooth tone with no overtones, like a tuning fork or a whistle. |
| `SQUARE` | `"square"` | Hollow and buzzy, like an old video game or a clarinet's low notes. |
| `SAW` | `"saw"` | Bright and brassy, the richest in overtones: a classic synthesiser sound. |
| `TRIANGLE` | `"triangle"` | Between sine and square: soft but a little reedy, like a flute. |
| `SOFT` | `"soft"` | A sine with a few gentle overtones: warm and round, good for melodies. |
| `NOISE` | `"noise"` | Random hiss with no pitch, like wind, the sea or a drum's snare. The frequency is ignored. |

<a id="const-CONSTANTS-TUNING"></a>
### `f.CONSTANTS.TUNING`

The tuning for melody(). Used by: `sound.melody`.

| Name | Word | What it does |
|---|---|---|
| `EQUAL` | `"equal"` |  |
| `JUST` | `"just"` |  |

<a id="const-CONSTANTS-ANCHOR"></a>
### `f.CONSTANTS.ANCHOR`

The point of a mark that Mark.place() puts at x, y. Used by: `Mark.place`.

| Name | Word | What it does |
|---|---|---|
| `ORIGIN` | `"origin"` | The mark's own (0, 0): the point it was drawn around. The default. |
| `CENTER` | `"center"` | The middle of the mark's bounds(). |
| `TOP` | `"top"` | The middle of the top edge. |
| `BOTTOM` | `"bottom"` | The middle of the bottom edge. |
| `LEFT` | `"left"` | The middle of the left edge. |
| `RIGHT` | `"right"` | The middle of the right edge. |
| `TOP_LEFT` | `"top-left"` | The top-left corner of the bounds. |
| `TOP_RIGHT` | `"top-right"` | The top-right corner. |
| `BOTTOM_LEFT` | `"bottom-left"` | The bottom-left corner. |
| `BOTTOM_RIGHT` | `"bottom-right"` | The bottom-right corner. |

<a id="const-CONSTANTS-MARK_STYLE"></a>
### `f.CONSTANTS.MARK_STYLE`

Which paint Mark.place() uses. Used by: `Mark.place`.

| Name | Word | What it does |
|---|---|---|
| `OWN` | `"own"` |  |
| `CURRENT` | `"current"` |  |

<a id="const-CONSTANTS-SAVE_TEXT"></a>
### `f.CONSTANTS.SAVE_TEXT`

How save() keeps text. Used by: `save`, `Picture.save`.

| Name | Word | What it does |
|---|---|---|
| `LIVE` | `"live"` |  |
| `SHAPES` | `"shapes"` |  |

<a id="const-CONSTANTS-PROVIDERS"></a>
### `f.CONSTANTS.PROVIDERS`

The font providers for load_font(): a family found by its name. Used by: `load_font`.

| Name | Word | What it does |
|---|---|---|
| `GOOGLE_FONTS` | `"google_fonts"` |  |

<a id="const-CONSTANTS-KEY"></a>
### `f.CONSTANTS.KEY`

The named keys for key_down(), and the values f.key can hold for them. Used by: `key_down`, `f.key`.

| Name | Word | What it does |
|---|---|---|
| `UP` | `"up"` | The up arrow key. |
| `DOWN` | `"down"` | The down arrow key. |
| `LEFT` | `"left"` | The left arrow key. |
| `RIGHT` | `"right"` | The right arrow key. |
| `SPACE` | `"space"` | The space bar. |
| `ENTER` | `"enter"` | The Enter (Return) key. |
| `ESCAPE` | `"escape"` | The Esc key. On the desktop it also closes the sketch's window. |

<a id="const-CONSTANTS-MOUSE"></a>
### `f.CONSTANTS.MOUSE`

The values f.mouse_button can hold. Used by: `f.mouse_button`.

| Name | Word | What it does |
|---|---|---|
| `LEFT` | `"left"` |  |
| `CENTER` | `"center"` |  |
| `RIGHT` | `"right"` |  |

<a id="const-CONSTANTS-PAGE"></a>
### `f.CONSTANTS.PAGE`

The page sizes for size(), new_page() and page_size(). Used by: `size`, `new_page`, `page_size`.

| Name | Word | What it does |
|---|---|---|
| `A3` | `"A3"` |  |
| `A4` | `"A4"` |  |
| `A5` | `"A5"` |  |
| `B5` | `"B5"` |  |
| `LETTER` | `"Letter"` |  |
| `LEGAL` | `"Legal"` |  |
| `TABLOID` | `"Tabloid"` |  |

```py
import funground as f

f.size(400, 300)
f.background("white")
f.fill("black")
f.text_align(f.CONSTANTS.ALIGN.CENTER)
f.text("Middle", 200, 150)
f.blend_mode(f.CONSTANTS.BLEND.MULTIPLY)
```

See also: [`text_align`](text_and_fonts.md#fn-text_align), [`blend_mode`](fill_and_stroke.md#fn-blend_mode), [`rect_mode`](shapes.md#fn-rect_mode), [`COLORS`](#const-COLORS).
