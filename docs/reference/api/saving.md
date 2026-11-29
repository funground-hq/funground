<a id="saving"></a>
# Saving

Part of the [API reference](../API.md).

<a id="fn-save"></a>
## `f.save`

```py
f.save(path: 'str', *, text: 'CONSTANTS.SAVE_TEXT' = 'live', bleed: 'float' = 0, marks: 'bool' = False, dpi: 'float | None' = None) -> 'None'
```

Save this frame to a picture or document file.

The file is written when the frame is complete, and it holds everything that frame drew, including what comes after the call. In a script, it writes at once. A .png holds pixels. A .pdf or .svg holds a true vector drawing. A .dxf holds only the lines, in millimetres, for a laser cutter. A .gif or .mp4 records an animation (see save_gif and save_movie). Any other extension is an error that names the choices. In a document of several pages, a PDF holds every page.

A PNG is written at the screen's real resolution, so on a 2x display a 640 by 400 window gives a 1280 by 800 file. To choose the resolution for printing, give dpi. The page is then drawn again at that many dots per inch (a point is 1/72 inch, so the scale is dpi / 72), not stretched from the screen picture. A4 at dpi=300 is 2479 by 3508 pixels. The file says "300 dpi", so print software sizes it right. A page of more than 120 million pixels is refused; save a PDF instead. In an animated sketch, a PNG with dpi holds what this frame drew, as a PDF does, and not what earlier frames left on the canvas.

For a print shop, a PDF can have a bleed and crop marks. The bleed is extra picture beyond the edges of the page, so that no white line shows when the printer cuts the paper. Draw past the edges (at negative numbers, and beyond width and height) and that drawing appears in the bleed. A background() fills the bleed too. The page of your canvas stays the finished size: the PDF records it as its TrimBox, and the page grown by the bleed as its BleedBox. Crop marks are thin lines in registration colour (all four inks at 100 percent, so they print on every plate) outside the bleed at the four corners, 5 mm long, to show where to cut. Every page of a document of several pages gets the same bleed and marks.

One unit is a pixel on screen and a point (1/72 inch) in a PDF. So when the real size matters, save a PDF: f.size(f.mm(100), f.mm(100)) gives a page about 100 mm wide. An SVG keeps the plain number, so 640 units show at 640 pixels in a browser, like the window. A drawing or cutting program may open it at 3/4 of the real size, because it counts 96 pixels to the inch.

A PDF holds colours made by cmyk() as exact CMYK inks. Every other colour is RGB, tagged as sRGB.

A DXF is for a laser cutter or a cutting machine. It holds lines, not colours: every stroked shape is one line in millimetres on a layer named after its stroke colour ("RED", "BLUE", or a hex such as "1F5FBF"), so the cutter's program can cut one colour and engrave another. The stroke's width is not kept, because a laser cuts along the middle. A dashed stroke is written as its dashes. A shape with a fill and no stroke, such as text, is written as its outline on its fill colour's layer. The same line drawn twice is written once. Backgrounds, pictures, gradients and see-through colours are left out. Draw with f.mm() so the sizes are true.

| Argument | Meaning |
|---|---|
| `path` | the file name. Its ending decides the kind: ".png", ".pdf", ".svg" or ".dxf". |
| `text` | for a PDF or SVG only. "live" (the default) keeps text real and editable. "shapes" draws every letter as a shape, so the file looks right without the font. A PNG ignores it. |
| `bleed` | for a PDF only. How far to extend the page on each side, in points. Use mm() to say it in millimetres: bleed=f.mm(3). The start is 0. |
| `marks` | for a PDF only. True adds crop marks outside the bleed. The start is False. |
| `dpi` | for a PNG only. The resolution in dots per inch, above 0, such as 300. Each side is its size in points times dpi / 72, rounded to the nearest pixel. Leave it out for the screen's resolution. |

**Raises.**

- `ValueError`: the file ending is not one that save() knows, text is not "live" or "shapes", the bleed is below 0, dpi is 0 or less, bleed or marks is used for a file that is not a PDF, dpi is used for a file that is not a PNG, or the picture would be more than 120 million pixels.
- `TypeError`: the bleed or dpi is not a number, or marks is not True or False.

```py
import funground as f

f.size(400, 300)
f.background("white")
f.circle(200, 150, 160)
f.save("my_sketch.png")    # writes a file next to your sketch
f.save("poster.png", dpi=300)    # sharper, for print
f.save("box.dxf")    # only the lines, in mm, for a laser cutter
```

See also: [`save_frames`](#fn-save_frames), [`save_gif`](#fn-save_gif), [`save_movie`](#fn-save_movie), [`new_page`](motion_and_pages.md#fn-new_page), [`mm`](ground.md#fn-mm).

<a id="fn-save_frames"></a>
## `f.save_frames`

```py
f.save_frames(pattern: 'str', count: 'int') -> 'None'
```

Save this frame and the next ones as numbered picture files.

| Argument | Meaning |
|---|---|
| `pattern` | the file name with a run of # signs, which becomes the frame number. "frames/####.png" gives frames/0001.png, frames/0002.png and so on. |
| `count` | how many frames to save in all, this one included. |

```py
import funground as f

def setup():
    f.size(200, 150)
    f.save_frames("frames/####.png", 4)    # four numbered pictures

def draw():
    f.background("white")
    f.circle(f.frame_count * 10, 75, 40)
f.run(max_frames=4)
```

See also: [`save`](#fn-save), [`save_gif`](#fn-save_gif), [`save_movie`](#fn-save_movie).

<a id="fn-save_gif"></a>
## `f.save_gif`

```py
f.save_gif(path: 'str', seconds: 'float') -> 'None'
```

Record the next few seconds of an animated sketch into a GIF.

The GIF loops for ever. Each frame lasts 1 divided by the frame rate. It needs Pillow (install funground[extras]) or ffmpeg. It is an error to call it again while recording, or in a script (use frame_duration() and save() for a script).

| Argument | Meaning |
|---|---|
| `path` | the file name. It must end in ".gif". |
| `seconds` | how long to record, starting from the next frame. |

```py
import funground as f

def setup():
    f.size(200, 150)
    f.save_gif("spin.gif", 0.2)    # the first 0.2 seconds

def draw():
    f.background("white")
    f.circle(f.frame_count * 10, 75, 40)
f.run(max_frames=10)
```

See also: [`save_movie`](#fn-save_movie), [`save_frames`](#fn-save_frames), [`frame_duration`](motion_and_pages.md#fn-frame_duration).

<a id="fn-save_movie"></a>
## `f.save_movie`

```py
f.save_movie(path: 'str', seconds: 'float') -> 'None'
```

Record the next few seconds of an animated sketch into an MP4 movie.

It needs ffmpeg on your PATH. A canvas with an odd width or height is padded by one pixel.

| Argument | Meaning |
|---|---|
| `path` | the file name. It must end in ".mp4". |
| `seconds` | how long to record, starting from the next frame. |

```py
import funground as f

def setup():
    f.size(200, 150)
    f.save_movie("spin.mp4", 0.2)    # the first 0.2 seconds

def draw():
    f.background("white")
    f.circle(f.frame_count * 10, 75, 40)
f.run(max_frames=10)
```

See also: [`save_gif`](#fn-save_gif), [`save_frames`](#fn-save_frames), [`frame_duration`](motion_and_pages.md#fn-frame_duration).
