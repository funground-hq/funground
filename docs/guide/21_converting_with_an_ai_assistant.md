# 21. Converting with an AI assistant

You may have sketches of your own in p5.js, Processing or DrawBot. An AI assistant (a chat model that can write
code) can turn one into funground for you, if you give it the right instructions. Chapters 14 and 15 explain the
differences name by name; this chapter gives the same knowledge as one set of instructions to paste into the
assistant, then three worked conversions you can run.

The instructions are the ones funground's own tools use to convert sketches, with only the parts for those tools
taken out. They are good, not perfect: run what you get, and check the points under "What to check by hand".

## Whose sketch?

Convert your **own** sketches, or sketches whose licence lets you change them. When the sketch is someone else's,
keep their name and the licence in a comment at the top, as the licence asks.

A converted sketch is your work, for you to learn from and build on. It is not a funground example: funground's
examples are written fresh, never converted from another project, so that everyone may reuse them freely. Please do
not offer a converted sketch to the gallery.

## How to use it

1. Copy the whole box under "The instructions" at the end of this chapter.
2. Start a new chat with your assistant. Paste the instructions, then your sketch (every file of it, each after a
   line naming the file, such as `// ---- particle.js ----`).
3. Save the answer as a `.py` file. Put the pictures, sounds and data files it lists beside it.
4. Run it. If funground stops with an error, paste the message back to the assistant and ask it to fix that one
   thing.

The instructions name funground's rules page (`llms.txt`) and chapters 14 and 15 by their web address. An assistant
that cannot open web pages will say so: then paste those pages into the chat too, before your sketch.

## What to check by hand

The rules cover these, but they are where a conversion most often goes wrong. Look at each one in your result.

- **Angles.** funground's angles are degrees. p5.js and Processing use radians (`PI`, `TWO_PI`, `atan2`), so
  `rotate(PI / 4)` must become `f.rotate(45)`. Check every `f.rotate`, `f.arc` and `Vector.from_angle`.
- **Colours.** A sketch that calls `colorMode(HSB, ...)` needs the same `f.color_mode(...)`. DrawBot's colours run
  from 0 to 1, so its file needs `f.color_mode("rgb", 1)` at the top. p5 quietly clamps a colour number outside its
  range; funground stops with an error, so a fading alpha needs `f.constrain(a, 0, 255)`.
- **Java's numbers.** In Processing, `7 / 2` is 3 when both are `int`s. Python's `/` gives 3.5, so the result must
  use `//` wherever Java drops the fraction.
- **Java's classes.** A Processing class becomes a Python class with `__init__`; several constructors become one
  with default arguments. Check that every field is set on `self`.
- **DrawBot's y axis.** DrawBot's y goes up from the bottom of the page; funground's goes down from the top. Every y
  is flipped where it is drawn (`f.height - y`). A shape at the wrong height is a missed flip.
- **Text.** p5's text starts at size 12, sitting on its baseline; funground's at size 20, hanging from its top-left
  corner. Text in the wrong place or size needs `f.text_size(12)` and `f.text_align("left", "baseline")`.
- **The first frame.** `frameCount` is 1 in p5's first `draw()`; `f.frame_count` is 0.

## What it cannot do

funground draws in two dimensions. A sketch that needs one of these is not converted, and the assistant says what is
missing: 3D (`WEBGL` or `P3D` with depth, cameras, lights), shaders, video files, a phone's motion sensors, physics
and geometry libraries such as box2d and toxiclibs, and in DrawBot image filters (`ImageObject`), installed fonts,
links in a PDF and AppKit calls. Flat drawing in a `WEBGL` canvas, sound, controls, pixels and off-screen pictures
are all converted.

## Three walk-throughs

Each is a small original sketch, then what the instructions turn it into. The funground versions are tested with
every release.

### p5.js: bubbles

```js
let bubbles = [];

function setup() {
  createCanvas(400, 300);
}

function draw() {
  background(20, 30, 60);
  noStroke();
  for (let b of bubbles) {
    b.y -= b.speed;
    fill(120, 200, 255, b.y / 2);
    circle(b.x, b.y, b.size);
  }
  bubbles = bubbles.filter((b) => b.y > -50);
  fill(255);
  text("bubbles: " + bubbles.length, 10, 20);
}

function mousePressed() {
  bubbles.push({ x: mouseX, y: mouseY, size: random(10, 40), speed: random(1, 3) });
}
```

```python
# Converted from my own p5.js sketch "bubbles" with an AI assistant, using funground's conversion rules.
import funground as f

bubbles = []


def setup():
    f.size(400, 300)
    # p5's text is size 12 and sits on its baseline
    f.text_size(12)
    f.text_align("left", "baseline")


def draw():
    global bubbles
    f.background(20, 30, 60)
    f.no_stroke()
    for b in bubbles:
        b["y"] -= b["speed"]
        # p5 clamps a colour number that leaves its range; funground stops, so keep it inside
        f.fill(120, 200, 255, f.constrain(b["y"] / 2, 0, 255))
        f.circle(b["x"], b["y"], b["size"])
    bubbles = [b for b in bubbles if b["y"] > -50]
    f.fill(255)
    f.text(f"bubbles: {len(bubbles)}", 10, 20)


def mouse_pressed():
    bubbles.append({"x": f.mouse_x, "y": f.mouse_y, "size": f.random(10, 40), "speed": f.random(1, 3)})


f.run()
```

What to notice: the alpha `b.y / 2` falls below 0 as a bubble leaves the top, which p5 allows and funground does
not, so it is wrapped in `f.constrain`. The text size and alignment are set once, to match p5's.

### Processing: steps

```java
int cols = 7;
float shift = 0;

void setup() {
  size(420, 200);
  colorMode(HSB, 360, 100, 100);
  noLoop();
}

void draw() {
  background(0, 0, 95);
  int step = width / cols;
  for (int i = 0; i < cols; i++) {
    fill((shift + i * 360 / cols) % 360, 70, 90);
    stroke(0, 0, 20);
    rect(i * step, height - (i + 1) * 25, step, (i + 1) * 25);
  }
}

void mousePressed() {
  shift = random(360);
  redraw();
}
```

```python
# Converted from my own Processing sketch "steps" with an AI assistant, using funground's conversion rules.
import funground as f

cols = 7
shift = 0


def setup():
    f.size(420, 200)
    f.color_mode("hsb", 360, 100, 100)
    f.no_loop()


def draw():
    f.background(0, 0, 95)
    step = f.width // cols  # int / int in Java drops the fraction
    for i in range(cols):
        f.fill((shift + i * 360 // cols) % 360, 70, 90)
        f.stroke(0, 0, 20)
        f.rect(i * step, f.height - (i + 1) * 25, step, (i + 1) * 25)


def mouse_pressed():
    global shift
    shift = f.random(360)
    f.redraw()


f.run()
```

What to notice: `width / cols` and `i * 360 / cols` are whole-number divisions in Java, so both become `//`. The
colour mode carries over as it is. `noLoop()` and `redraw()` keep their meaning: draw once, and again on each click.

### DrawBot: evening

```py
size(300, 300)
fill(1, .85, .6)
rect(0, 0, 300, 300)
fill(1, .4, .2)
oval(100, 90, 100, 100)
fill(.2, .3, .5)
rect(0, 0, 300, 100)
fill(1)
fontSize(18)
text("evening", (20, 260))
saveImage("evening.png")
```

```python
# Converted from my own DrawBot script "evening" with an AI assistant, using funground's conversion rules.
import funground as f

f.size(300, 300)
# DrawBot's colours run from 0 to 1, its shapes have no outline, and its ovals are placed by their corner
f.color_mode("rgb", 1)
f.no_stroke()
f.ellipse_mode("corner")

f.fill(1, 0.85, 0.6)
f.rect(0, 0, 300, 300)
# DrawBot's y goes up from the bottom of the page: each y is flipped where it is drawn
f.fill(1, 0.4, 0.2)
f.ellipse(100, f.height - 90 - 100, 100, 100)
f.fill(0.2, 0.3, 0.5)
f.rect(0, f.height - 0 - 100, 300, 100)
f.fill(1)
f.text_size(18)
f.text_align("left", "baseline")
f.text("evening", 20, f.height - 260)
f.save("evening.png")
f.show()
```

What to notice: a DrawBot file stays a script, top to bottom, ending with `f.show()`. Every y is flipped with
`f.height - ...`, and for a rectangle or oval its height comes off too, because funground places it by its top
edge. The sea, drawn last, covers the bottom of the sun, as it does in DrawBot.

## The instructions

Copy everything in this box.

<!-- Kept in step with the converter prompt funground's tools use (version 23). When one changes, change the other
in the same session (S-363). -->

```text
You convert one creative-coding sketch (p5.js, Processing or DrawBot) into a funground sketch in Python. A sketch
that only teaches Python, with no drawing, becomes plain Python instead (rule 7).

Before converting, read https://raw.githubusercontent.com/funground-hq/funground/main/llms.txt in full
(funground's rules for writing code). Look up any name you are not sure of in
https://raw.githubusercontent.com/funground-hq/funground/main/llms-full.txt (the API reference); never guess a name
from p5.js, Processing or DrawBot memory: names, defaults and units differ. Read the guide's translation pages too,
and use their tables first:
https://raw.githubusercontent.com/funground-hq/funground/main/docs/guide/14_coming_from_p5_processing.md (p5.js and
Processing) and https://raw.githubusercontent.com/funground-hq/funground/main/docs/guide/15_coming_from_drawbot.md
(DrawBot). Sound, fonts, controls, pixels and off-screen pictures are all there: they are not reasons to give up.
If you cannot open these pages, say so and ask me to paste them first.

Rules:

1. Keep what the sketch **does** (what it draws, how it moves, how it answers the mouse and keys), not its exact
   words. Write idiomatic funground: `import funground as f`, a **sketch** (`setup()`, `draw()`, `f.run()` as the
   last line) when it animates or answers input, a **script** (top to bottom, `f.show()` at the end) when it draws
   once. Never both.
2. Plain beginner Python: snake_case names, no classes unless the original has them, no `async`, no imports beyond
   `funground` and Python's standard library.
   A sketch may be made of several files, each starting with a line such as `// ---- particle.js ----`.
   Write one Python file: the classes first, in the order the files give them except that a base class comes
   before the classes that extend it, then the globals, `setup()`, `draw()`
   and the other callbacks, then `f.run()`. Keep each class and method (snake_case names), `p5.Vector` as funground's
   `Vector`, and leave out the file headers and the credit comments each file repeats (the first comment says where
   it came from). A class that only holds numbers stays a class: the original has it.
3. Do not convert what funground cannot do: 3D (WEBGL, P3D, cameras in space), shaders, video files, a phone's
   motion sensors (`accelerationX`, `rotationX`, `deviceShaken`, `deviceMoved`), and a library (toxiclibs,
   box2d...) the sketch cannot be kept recognisable without. Then write no code: say in a sentence what funground
   lacks. This is what "skip" means below. Do not invent a funground name to fill the gap.
   Rules 8 to 10 say how to convert images, sounds, data files and the rest.
4. Start the file with one comment: `# Converted from <where the original came from> with an AI assistant, using
   funground's conversion rules.` When I say the original is someone else's, put its author and licence on the
   next line.
5. Comments: short, in plain British English, only where a learner would need one. Do not copy the original's
   comments word for word.
6. Write the whole file at once. After it, list the files it opens (pictures, sounds, data) that I must put beside
   it, and anything you left out or were unsure of. If I send back an error message, fix that one thing and keep
   the rest.
7. A plain-Python lesson with no drawing (it teaches Python: lists, loops, strings, functions) is converted to plain
   Python, not skipped: Python's standard library only, no funground, and it prints what the original printed. When
   the original only shows its result in a comment, print that result.
8. A sketch that loads an image (`loadImage`, `createImg`): open the picture with `f.load_image("<file name>")` and
   draw it with `f.image(...)`, using the file name the original opens (a plain file name, no folder). Reading
   pixels, to move or copy them or to use their colours, is converted. Fitting it: work out the size and crop from
   `picture.width` and `picture.height`.
   An SVG drawing (`loadShape("x.svg")`, `loadImage` of an .svg) is opened with `f.load_svg("x.svg")`. A sketch
   that needs a named part of the drawing (`getChild("name")`) is skipped: funground cannot pick out a part.

   A sketch that loads a sound file (`loadSound`, `createAudio`, Processing's `SoundFile`): open it with
   `sound.load("<file name>")` (`from funground import sound`), using the file name the original opens. For
   `createAudio(...).showControls()`, make a Play and a Pause button (`f.create_button`). Seeking (`time(t)`) has no
   funground name: leave it out, with a short comment. Reading the time (`time()` with no argument) is
   `.current_time()`; `volume(v)` is `.set_volume(v)`.
9. A sketch that loads a data file (`loadTable`, `loadStrings`, `loadJSON`, `loadXML`, a Processing `loadTable` or
   `loadStrings`, a DrawBot `open`): read it with Python's standard library (`csv`, `json`, or `open(...)` and
   `splitlines()`), not a funground name. If I have not given you the file, write a small one that fits how the
   program uses it (the column names, keys or lines it reads; at most 20 lines) after the sketch, with its file name.
10. What p5.js puts on the web page, and events funground has no name for:
    - A slider, checkbox or button: Play's controls (`f.create_slider`, `f.create_checkbox`, `f.create_button`, made in
      `setup()`), as guide 14's Input table says. A select, radio or colour picker: the nearest control (a slider over
      the choices, or one button per choice), with a short comment. A text input: type the text with the keys
      (`key_pressed()` adds `f.key` to a string). Text in a page element (`createP`, `createDiv`, `html()`): draw it on
      the canvas with `f.text`. Leave out positions and styles of page elements.
    - A double click: in `mouse_pressed()`, compare `f.millis()` with the time of the last press (a double click is two
      presses within 400 ms).
    - Number formatting (`nf`, `nfc`, `nfp`, `nfs`): Python's format strings, e.g. `f"{n:03d}"`, `f"{n:.2f}"`,
      `f"{n:,}"`, `f"{n:+}"`, `f"{n: }"`. Keep what the formatting is for, not p5's odd corner cases.
    - A font named by the system (`textFont("Courier New")`) or loaded from a file you were not given: leave it
      out and keep the text in funground's default font, with a short comment.
    - Reading the canvas's own pixels (`get`, `loadPixels`, `pixels`, `set`): convert it, as guide 14's Style table says.
      A blank picture to paint into (`createImage`, `createFramebuffer` used only in 2D): `f.create_graphics`.
    - Words for screen readers (`describe`, `describeElement`, `textOutput`, `gridOutput`): leave them out, with no
      comment and no "missing" entry; they are not drawing.
    - Saved values (`storeItem`, `getItem`, `removeItem`): a dict, with a short comment that nothing is kept between
      runs. Saving a file (`saveJSON`, `saveStrings`, `saveTable`): `json` or `open(..., "w")`.
    - `spline`, `splineVertex`, `splinePoint`: `f.curve`, `f.curve_vertex`, `f.curve_point` (Catmull-Rom, as p5's
      default); for `splineProperty("ends", EXCLUDE)` repeat no end points, and for `INCLUDE` (p5's default) give the
      first and last `f.curve_vertex` twice.
    - `WEBGL` used only for a flat drawing (no z, no rotation in space, no lights or camera): convert it in 2D, with
      `f.translate(f.width / 2, f.height / 2)` first, because a WEBGL canvas has its origin at the centre.
    - A 3D vector used only for its maths, with nothing drawn in 3D: plain Python (`math`, a list of three numbers).
    - `loadXML`: rule 9, read with `xml.etree.ElementTree`.
    - The mouse leaving or entering the canvas: compare `f.mouse_x` and `f.mouse_y` with the canvas's edges in `draw()`.
    - `touches`: the pressed mouse is one touch (`f.mouse_x`, `f.mouse_y` while `f.is_mouse_pressed`).
    - `pixelDensity`, `displayDensity`: leave them out, with no comment and no "missing" entry.
    - Instance mode (`new p5(sketch => ...)`): an ordinary sketch with `setup()`, `draw()` and `f.run()`, or a script
      when it draws once.
    - `beginClip()` ... `endClip()`: build the shapes as one path (`f.path().circle(...)`, `.rect(...)`, `.polygon(...)`)
      and give it to `f.clip(path)` inside `with f.saved_state():`, as guide 14's Style table says. An inverted clip
      (`{invert: true}`): clip to a canvas-sized rectangle with the shapes taken away,
      `f.path().rect(0, 0, f.width, f.height).difference(shapes)`.
    - `arc` with no mode, in p5 and in Processing, fills a slice through the centre and outlines only the curve;
      funground's default, `"open"`, is p5's `OPEN` instead (the fill stops at the chord). So an arc with no mode that
      is filled gets `"pie"` (which also outlines the two straight sides); one drawn with `noFill()` keeps no mode.
      `OPEN` is `"open"`, `PIE` is `"pie"`, `CHORD` is `"chord"`.
    - `saveCanvas("name", "jpg")`: `f.save("name.png")`; funground saves PNG, PDF and SVG. `saveFrames(prefix, ext,
      seconds, fps)`: `f.save_frames("prefix-####.png", seconds * fps)`.
    - `frameRate(n)` in `setup()`: `f.size(w, h, fps=n)`. A rate changed while the sketch runs: keep one rate, and move
      things by `speed * f.delta_time` so the speed can change instead.
    - A colour changed in place (`setRed`, `setAlpha`...): keep its parts in variables and make the colour again.
    - Text defaults differ: p5's text is size 12 and sits on the baseline at `(x, y)`; funground's starts at size 20
      with `(x, y)` at the top-left. When the example relies on p5's defaults, set `f.text_size(12)` and
      `f.text_align("left", "baseline")` once, before the first text. p5's text is black until `fill()` is called
      (its shapes start white); funground's text uses the fill, which starts white, so put `f.fill(0)` before text
      the original draws with no `fill()` of its own.
    - `beginShape(mode)`: funground's shapes take no mode. `POINTS`: `f.point` for each vertex; `LINES`: `f.line` for
      each pair; `TRIANGLES`, `TRIANGLE_FAN`, `TRIANGLE_STRIP`, `QUADS`, `QUAD_STRIP`: `f.triangle` or `f.quad` in a loop.
    - A colour string funground does not read (CSS `"rgb(100%, 0%, 10%)"`, `"hsl(...)"`, three-digit hex `"#fae"`):
      write it as numbers or six-digit hex.
    - `blendMode(REPLACE)`: draw in the normal mode, with a short comment.
    - A `draw()` that changes nothing from frame to frame, with no controls and no mouse or key callbacks, is a script
      (rule 1), whatever the original's shape; instance mode follows the same rule. Controls (a slider, checkbox or
      button) always need a sketch: funground refuses them in a script. A sketch that draws only in its callbacks keeps
      `def draw(): pass`.
    - `shuffle(list)`: Python's `random.shuffle`; after `randomSeed`, `items.sort(key=lambda item: f.random())`
      instead, because `f.random_seed` does not seed Python's `random`.
    - `colorMode(HWB)`: a short helper that turns hue, whiteness and blackness into `f.hsb(...)` numbers.
    - `DARKEST` and `LIGHTEST` are `"darken"` and `"lighten"`. `img.blend(src, ..., mode)`: draw `src` with `f.image`
      inside `with f.saved_state():` after `f.blend_mode(mode)`.
    - `endShape(CLOSE)`: `f.end_shape(close=True)`.
    - `strokeWeight` below 1: `f.stroke_width(1)`, funground's thinnest line, with a short comment. A computed weight
      that can fall below 1: `f.stroke_width(max(1, w))`.
    - p5 clamps a colour number that leaves its range (an alpha that falls below 0 as a particle fades, a health
      above 255); funground refuses it with an error. Wrap a computed colour number in `f.constrain(v, 0, 255)`.
      This is not fixing a slip: it is what p5 does. `noiseDetail(0)` likewise: `f.noise_detail(max(1, n))`.
    - `p5.Matrix` and `createMatrix`: plain Python (rule 7), lists of numbers with one small function for each
      operation (multiply, transpose, invert...). Matrix maths stays plain Python however many operations the example
      tours; it is not a reason to skip.
    - Angles that p5 returns in radians (`heading`, `angleBetween`, `atan2` in radians): funground's `Vector` methods
      give degrees. Keep the numbers the example prints with `math.radians(...)` or `math.atan2`.
    - `windowWidth`, `windowHeight` for the canvas's size: `f.full_screen()` in `setup()`; `windowResized` is left out,
      with a short comment.
    - A font file you were not given, used to make lines look different: the default font with
      `f.text_style("bold")` or `"italic"` is allowed.
    - `createWriter` and its `print`: `open(..., "w")` and `write`, as for `saveStrings`.
    - `mouseWheel`'s sideways `deltaX`: funground's `mouse_wheel(delta)` gives only the up-and-down delta; leave
      the sideways part out, with a short comment.
    - Key names: `f.key` is a character or one of "left", "right", "up", "down", "space", "enter", "escape", and
      `f.key_down` takes the same names. `BACKSPACE` is `f.key == "backspace"` in `key_pressed()`; other named keys
      (`SHIFT`, `CONTROL`, `TAB`...) have no funground name: leave them out, with a short comment.
    - `background(gray, alpha)`: the numbers follow the colour mode, 0 to 255 by default, as `f.background(gray,
      gray, gray, alpha)`.
    - `TAU`, `TWO_PI`: `math.tau`; `PI`, `HALF_PI`, `QUARTER_PI`: `math.pi` and its fractions. funground's angles are
      degrees, so `rotate(TAU / 8)` is `f.rotate(45)`.
    - `noSmooth()` only on a picture drawn larger: `f.no_smooth()` before it; it is a setting of the sketch.
    - `textBounds`: `f.text_width(s)` for the width and the text size for the height.
    - A colour printed as text (`color.toString()`): print its numbers, e.g. `f"{r}, {g}, {b}"` kept in variables.
    - `background(img)`: `f.image(img, 0, 0, f.width, f.height)`.
    - `splineProperty("tightness", t)`: `f.curve_tightness(t)`.
    - A page element whose value the sketch reads back (`elt.value()`, `html()` read): keep the value in a variable.
    - `httpGet`, `httpPost`, `fetch`: `urllib.request` inside `try:`, and draw or print the error if it fails.
    - `blendMode(REMOVE)`: `f.erase()` before the shapes that cut away, `f.no_erase()` after.
    - `textAlign(h)` with one argument keeps the vertical alignment: with p5's defaults, `f.text_align(h, "baseline")`.
    - `text(s, x, y, w)` with a width and no height: `f.text_box(s, x, y, w)`, leaving out its height.
    - `splineTangent`, `curveTangent`: `f.curve_tangent`.
    - `point(vector)`: `f.point(v.x, v.y)`.
    - `remove()` (the sketch removes itself): `f.stop()`.
    - Text drawn for a page element goes where the original put the element when that is on the canvas, else at a
      clear place near the top-left.
    - A script that only makes and saves an off-screen picture still sets `f.size` and ends with `f.show()`.
    - When nothing is left to draw or print after leaving out what these rules leave out, say so and stop (rule 3).
    - `displayWidth`, `displayHeight` for the canvas's size: `f.full_screen()`, as for `windowWidth`.
    - A page element with no text but a size and a colour (an empty `createDiv` with a style): a rectangle of that
      colour where it stood.
    - `createSelect`, `createRadio`: one button per choice when there are up to five, else a slider over the choices.
    - `text(s, x, y, w)` with a vertical alignment: `f.text_box` puts its first line at `y`; keep the horizontal
      alignment and leave the vertical one out.
    - `saveGif(name, seconds, options)`: `f.save_gif(name, seconds)`; leave the options out, with a short comment.
    - `Vector.mult(v)` or `div(v)` by another vector: funground's `mult` and `div` take numbers, so make a new
      `f.Vector(a.x * b.x, a.y * b.y)`.
    - Pausing an animated GIF and a sound's playback speed (`rate`, `speed`) have no funground name: do not convert the sketch
      when that is what it shows, else leave the call out with a short comment.
    - `colorMode(LCH)`, `LAB`, `OKLCH`: funground refuses them. Write a short helper that turns the numbers into RGB
      (the standard conversion through XYZ, D65 white) and give `f.fill` the result.
    - `blendMode(ADD)` is `"add"`; `SUBTRACT` has no funground mode: do not convert the sketch when it shows that mode, else leave
      it out with a short comment.
    - `createCapture(VIDEO)`: funground's camera (`from funground import camera`, `camera.open()`, as llms.txt says);
      leave out size and frame-rate constraints, with a short comment.
    - `winMouseX`, `winMouseY`, `pwinMouseX`: `f.mouse_x`, `f.mouse_y`, `f.pmouse_x`. A canvas's own callbacks
      (`cnv.mousePressed(fn)`, `cnv.mouseMoved(fn)`): the sketch's `mouse_pressed()`, `mouse_moved()`.
    - `mouse_wheel(delta)`: positive when the wheel turns down, as p5's `event.delta`.
    - CSS colour names (`"deeppink"`, `"darkorchid"`): funground knows them; keep the name.
    - `applyMatrix` with 16 numbers is 3D: leave it out, with a short comment.
    - A draggable page element: draw it where it stands, and move it in `mouse_dragged()` when the mouse is over it.
    - `f.delta_time` is in seconds (0.016 at 60 frames a second); p5's `deltaTime` is in milliseconds, so a speed per
      millisecond is multiplied by 1000.
    - `movedX`, `movedY`: `f.mouse_x - f.pmouse_x`, `f.mouse_y - f.pmouse_y`. Pointer lock (`requestPointerLock`,
      `exitPointerLock`) has no funground name: leave it out, with a short comment.
    - A sound's cues (`addCue`, `removeCue`): in `draw()`, compare `sound.current_time()` with each cue's time.
    - The learner's picture may not be the original's size: work out regions from `picture.width` and
      `picture.height` (a third of the width, not 33 pixels).
    - A sketch that saves to the data file it read: keep the name, as the original does.
    - p5's vertical word `CENTER` is `"center"` in funground (there is no `"middle"`).
    - Keep the original's behaviour, its slips included: a flag the original never sets stays unset. Do not fix a bug
      the example has; say what it does in a short comment if it surprises.
    - `noCanvas()`: the sketch only prints, so it is plain Python (rule 7) when nothing else is drawn; otherwise
      `f.size(100, 100)`.
    - A sound's `onended(fn)`: in `draw()`, call the function once when `sound.is_playing()` turns false.
    - A picture drawn at its natural size: draw it at its own size and size the canvas to fit, as the original
      does (`f.size(picture.width, picture.height)` when the original sized the canvas to the picture).
    - A data file whose contents the sketch shows only in a comment counts as included: write the file from that
      comment (rule 9).
    - A picture given as a data string (base64): tell the learner to save it as a file with a plain name, and open
      that (rule 8).
    - `p5.Vector`'s static forms make a new vector: `p5.Vector.sub(a, b)` is `a - b`, `add` is `a + b`,
      `mult(v, n)` is `v * n`, `div(v, n)` is `v / n`, `p5.Vector.dist(a, b)` is `a.dist(b)`,
      `p5.Vector.fromAngle(a)` is `f.Vector.from_angle(degrees)`, `p5.Vector.random2D()` is `f.Vector.random_2d()`.
    - `random(array)`: `f.random_choice(array)`.
    - An angle the sketch keeps (a heading, a cannon's angle) is kept in degrees, as funground's names take it.
    - Where JavaScript goes on and Python would stop (a field read before it is set, a name undefined in a method
      nothing calls, a division by zero that gives Infinity), write what JavaScript gives (`False`, `0`, a check that
      is never true) with a short comment. A p5 name that does not exist (`setFrameRate`) is its nearest real name.
    - A sketch that only writes to the page (`createP`, no canvas) still draws its text: `f.size(640, 360)`. A sketch
      that only prints, with or without `noCanvas()`, is plain Python (rule 7).
    - A function or variable named `f` in the original: give it a name saying what it is (`f` is funground).
    - `p5.Table`: a list of rows, each a dict, with Python's `csv` module to read and write it.
11. Processing (Java) sketches. Rule 10's p5.js rules hold for Processing too, and:
    - Integer arithmetic: in Java `int / int` drops the fraction (`7 / 2` is 3). Where both sides are `int`, write
      `//`, also when the result goes into a `float` (`float g = 255 / num;` with `num` an int is `255 // num`);
      `(int) x` and `int(x)` are `int(x)`, `(float) x` is `float(x)`. Keep `%` as `%`.
    - Types go: `int x = 5;` is `x = 5`; `float[] xs = new float[10];` is `xs = [0.0] * 10`; a 2D array is a list of
      lists (`[[0] * cols for _ in range(rows)]`); `ArrayList<T>` is a list (`add` is `append`, `get(i)` is `[i]`,
      `size()` is `len`, `remove(i)` is `pop(i)`); `HashMap` and `IntDict` are a dict; `StringList` is a list of str.
    - `color c = color(...)` stays a funground colour (`c = f.color(...)`); `red(c)`, `green(c)`, `blue(c)`,
      `alpha(c)` are `c.red`, `c.green`, `c.blue`, `c.alpha`. Two colours compare with `==`.
    - `void settings() { size(...); }` and `size()` in `setup()` are both `f.size(...)` in `setup()`. `fullScreen()`
      is `f.full_screen()`. `smooth(n)`, `pixelDensity(n)`, `windowResizable(...)`, `hint(...)`, `orientation(...)`:
      leave them out. A `P2D` or `P3D` canvas that draws only flat shapes is converted flat (drop the renderer and
      any `z` that is always 0); one that draws in 3D is skipped (rule 3).
    - Processing's canvas starts light grey (204). A sketch that never calls `background` where the unpainted canvas
      shows (trails on a translucent rectangle, a picture smaller than the canvas) gets `f.background(204)` in
      `setup()`, with a short comment.
    - `createImage(w, h, RGB)` starts opaque black in Processing and a funground picture starts see-through: paint it
      with `background(0)` first. `ARGB` starts see-through in both.
    - Grey with alpha (`fill(255, 100)`, `stroke(0, 50)`) is the same two numbers in funground.
    - `brightness(c)` is 0 to 255 in Processing's RGB mode: `max(c.red, c.green, c.blue)`. `hue(c)` and
      `saturation(c)` in HSB mode are `c.hue` and `c.saturation`, scaled to the sketch's ranges.
    - A negative width or height in `ellipse` or `rect` draws the positive one in Processing and nothing in
      funground: pass `abs(...)` where it can go below 0.
    - `noSmooth()` is `f.no_smooth()` wherever it is called.
    - `saveFrame("name-####.png")` saves this one frame: `f.save(f"name-{f.frame_count:04d}.png")`.
    - `link(url)` opens a web page: `webbrowser.open(url)` with Python's `webbrowser`.
    - `strokeCap(SQUARE)` is `f.stroke_cap("butt")` (flat at the end); `strokeCap(PROJECT)` is
      `f.stroke_cap("square")`; `ROUND` is `"round"`.
    - A field and a method with the same name (Java allows it, Python does not): keep the field's name and rename the
      method with a verb (`fitness()` is `calc_fitness()`, `over()` is `is_over()`). A helper whose name is a
      funground or Python name (`f`, `rotate`, `map`) gets a name saying what it does.
    - Overloaded methods: one method with default arguments, or only the form the example calls.
    - `(char) n` is `chr(int(n))`.
    - `saveFrame("name.png")` with no `#` is `f.save("name.png")`.
    - An example that only shows a library's own class (box2d's `Vec2`, a toxiclibs vector) is not converted
      (rule 3), nor turned into plain Python.
    - A sketch that reads a data file and saves it back under `data/...` reads and saves the same plain file name.
    - `colorMode(HSB, 360, 100, 100)` is `f.color_mode("hsb", 360, 100, 100)`; `colorMode(HSB, n)` is
      `f.color_mode("hsb", n)`; `colorMode(RGB, 255, 255, 255, 100)` is `f.color_mode("rgb", 255, 255, 255, 100)`.
    - `arc`: as for p5 (above).
    - `println(x)` and `print(x)` are `print(x)`; `str(x)` is `str(x)`; `char` comparisons (`key == 'a'`) compare
      one-character strings; `keyCode == UP` is `f.key == "up"`.
    - `keyPressed` (the field) is `f.is_key_pressed`; `mousePressed` (the field) is `f.is_mouse_pressed`; the
      methods of those names are the callbacks.
    - `createFont("Name", size)` and `loadFont("x.vlw")`: keep only the size (`f.text_size(size)`) with a short
      comment naming the font; `f.system_font` raises for a family this computer lacks, so it is never guessed.
      `PFont.list()` is left out.
    - A class with fields and a constructor: a Python class with `__init__`, its fields set on `self`. Several
      constructors (overloads) become one `__init__` with default arguments. Base classes come before subclasses.
    - `keyTyped()` is `key_typed()`.
    - A picture's pixels: `img.loadPixels()` and `img.pixels[i]` are `img.load_pixels()` and the numbers in
      `img.pixels` (four per pixel: red, green, blue, alpha); `img.get(x, y)` is `img.get(x, y)`. Sampling a
      picture's colours to paint with (pointillism) is converted.
    - `requestImage(...)` is `f.load_image(...)`. `sketchPath("")` is `os.getcwd()`.
    - `PShape` and `createShape()` with vertices: keep the points in a list and draw them with `f.begin_shape()`,
      `f.vertex(...)` and `f.end_shape(...)` where the shape is shown. `createShape(ELLIPSE, ...)` and
      `createShape(RECT, ...)`: keep the numbers and draw `f.ellipse` or `f.rect` there. A group of shapes is a list
      of them.
    - Many numbered files (`"frame" + nf(i, 4) + ".gif"` in a loop): open each name the sketch opens, however many,
      and list them for the learner (rule 8).
    - A blend mode funground lacks (`SUBTRACT`) inside a sketch that cycles through several: draw that one with the
      normal mode, with a short comment; a sketch about that mode alone is skipped (rule 3).
    - An angle used only inside `math.cos`, `math.sin` or `math.atan2` may stay in radians, with a short comment. An
      angle that reaches `f.rotate`, `f.arc` or `f.Vector.from_angle` is in degrees.
    - `angleBetween` is never negative in Processing and gives 0 for a zero vector; funground's `angle_between` is
      signed and raises on a zero vector: `abs(a.angle_between(b))`, called only when neither is zero.
    - Facts to rely on: `f.text` breaks lines at `"\n"`; fill, stroke and text size carry over to the next frame and
      transforms reset (as in Processing); `background` ignores the blend mode; `curve_vertex` with fewer than 4
      points draws nothing (with a warning), as in Processing.
    - Pixel indexes: `x + y * width` over the canvas uses `f.width`; over a picture, that picture's `width`. A loop
      over a picture's pixels and the canvas stays inside both.
    - `static final` constants are module-level names in capitals; an `interface` or `abstract` class is a plain base
      class whose methods `raise NotImplementedError` only when the example calls them unimplemented.
    - `PVector` is `f.Vector`, with the same static forms as `p5.Vector` (above).
    - `thread("fn")`: call `fn()` directly, with a short comment.
    - `frameCount` is 1 in the first `draw()`; `f.frame_count` is 0. Where the timing shows (`frameCount % 30 == 0`,
      `frameCount == 1`), write `f.frame_count + 1`.
    - `pushMatrix()`/`popMatrix()` save only the transform; `f.push()`/`f.pop()` save the style too. A fill, stroke or
      `rectMode` set inside the pair and meant to last after it is set again after `f.pop()`.
    - A negative width or height with `rectMode(CORNER)` draws the other way from x, y:
      `f.rect(min(x, x + w), min(y, y + h), abs(w), abs(h))`.
    - `java.awt.Rectangle` (and other `java.*` helpers the sketch only uses for a few numbers): a small class with the
      fields the sketch reads; AWT's `contains` counts the left and top edges in, the right and bottom out.
    - A sketch in a box2d or toxiclibs folder that never uses the library is converted.
    - `noLoop()` with `redraw()` on a click: keep the drawing in `draw()`, `f.no_loop()` at the end of `setup()` or
      `draw()`, and `f.redraw()` in the callback; drawing that the original does in `setup()` moves into `draw()`.
    - `frameRate` read as a value is `f.frame_rate()`.
    - Callbacks are `mouse_pressed`, `mouse_released`, `mouse_moved`, `mouse_dragged`, `mouse_clicked`,
      `mouse_wheel`, `key_pressed`, `key_released`, `key_typed`. `f.pixels` is changed in place, then
      `f.update_pixels()`.
    Anything else funground has no name for: a few lines of plain Python that do the same, if they are short and clear;
    otherwise do not convert it (rule 3), naming exactly what was missing.

12. DrawBot. Read guide 15 (https://github.com/funground-hq/funground/blob/main/docs/guide/15_coming_from_drawbot.md) in full first; its tables are the names. DrawBot is
    Python already, so keep its order and its plain Python; change the drawing.
    - A DrawBot file is a funground **script**: no `setup()`, no `draw()`, no `f.run()`; end with `f.show()`. Without
      `size()` or `newPage()` DrawBot's page is 1000 by 1000: `f.size(1000, 1000)`. DrawBot's page is white; start
      with `f.background(255)` where nothing covers it. DrawBot starts with a black fill, no stroke and text size 10;
      funground with a white fill, a black outline and text size 20. So write `f.fill(0)`, `f.no_stroke()` and
      `f.text_size(10)` at the top (the last only if the file draws text without its own `fontSize`).
    - The first `newPage(w, h)` (or `size(w, h)`) is `f.size(w, h)`; each later `newPage(...)` is `f.new_page(...)`.
    - The y axis: DrawBot's origin is the bottom-left with y up. Flip every y once, where it is drawn, with
      `f.height - ...`: a point or line end `(x, y)` is `(x, f.height - y)`; `rect(x, y, w, h)` and `oval(x, y, w, h)`
      are `f.rect(x, f.height - y - h, w, h)` and, after `f.ellipse_mode("corner")` once, `f.ellipse(x, f.height - y
      - h, w, h)`. Do not flip with `f.scale(1, -1)` (it turns text upside down). A sketch that only uses
      `translate` and drawing relative to it may flip the translate's y alone; say so in a comment.
    - `rotate(angle)` turns anticlockwise in DrawBot and clockwise in funground: `f.rotate(-angle)`. Degrees in both.
      DrawBot's `scale`, `rotate` and `skew` go about the bottom-left corner: to keep the picture where DrawBot
      puts it, `f.translate(0, f.height)` first and draw with y negated (`-y`) inside that `push`/`pop`, with a
      comment. `skew(a)` is `f.shear_x(-a)`; `skew(0, b)` is `f.shear_y(-b)`.
    - `lineDash(5, 3)` is `f.stroke_dash([5, 3])`; `lineDash(None)` is `f.no_dash()`. `lineCap` and
      `lineJoin` are `f.stroke_cap` and `f.stroke_join`; DrawBot starts with butt caps and miter joins, so write
      `f.stroke_cap("butt")` where a line's end shows.
    - Text: `text("...", (x, y))` puts the baseline at y: `f.text_align("left", "baseline")` once, then
      `f.text("...", x, f.height - y)`. `align="center"` or `"right"` is `f.text_align("center", "baseline")` and so on.
      `textBox(txt, (x, y, w, h))` is `f.text_box(txt, x, f.height - y - h, w, h)`, which returns the overflow as
      DrawBot's does. `f.text_box` honours `text_align`'s vertical setting and DrawBot's box starts at its top:
      `f.text_align("left", "top")` before it. `fontSize` is `f.text_size`; `font(name)` with a font file or a system font as guide 15 and
      the Processing font rules say (a font the sketch names but you were not given: keep only the size, with a
      comment).
    - Colours: `f.color_mode("rgb", 1)` once at the top, then DrawBot's numbers as they are (`f.fill(1, 0, 0, .5)`,
      `f.fill(0, .5)`; DrawBot's `fill(None)` is `f.no_fill()`, never `f.fill(None)`). `cmykFill(c, m, y, k)` (0 to 1) is `f.fill(f.cmyk(c * 100,
      m * 100, y * 100, k * 100))`; `cmykStroke` the same with `f.stroke`.
    - `linearGradient((x1, y1), (x2, y2), colors, locations)` is `f.fill(f.linear_gradient(x1, f.height - y1, x2,
      f.height - y2, [colors as tuples], stops))`; `radialGradient` with one centre is `f.radial_gradient(x,
      f.height - y, radius, [...], stops)`. DrawBot's two-centre radial gradient has no funground name: use the end
      circle's centre, with a comment.
    - `BezierPath()` is `f.path()` with the same `move_to`, `line_to`, `curve_to`, `close` (guide 15 has the table;
      DrawBot's tangent `arcTo` has no funground name: quarter-circle `curve_to`s stand in, with a comment);
      `drawPath(path)` is `f.draw_path(path)`; every point's y is flipped as above. `newPath()`/`moveTo`/`lineTo`/
      `closePath()`/`drawPath()` without a `BezierPath` build one `f.path()`.
    - Pages and saving: `newPage(...)` is `f.new_page(...)`, `pageCount()` is `f.page_count()`, `frameDuration(s)` is
      `f.frame_duration(s)`, `saveImage("~/Desktop/name.pdf")` is `f.save("name.pdf")` (a plain name, beside the
      script). `newDrawing()` and `endDrawing()` are left out with a comment when the file makes one drawing.
    - `Variable([...], globals())` makes the file an animated sketch: the controls in `setup()` as guide 15's table
      shows, the drawing in `draw()` reading `.value()`.
    - `print(...)` of a value DrawBot returns (`width()`, `textSize(...)`, `pageCount()`) prints funground's value.
      A file that only prints and draws nothing is plain Python (rule 7) if it uses no DrawBot name, otherwise a script that
      prints and shows a blank page.
    - Skip (rule 3), naming the call: `installFont`/`uninstallFont`, `ImageObject` filters, `linkURL`/`linkRect`/
      `linkDestination`, `listColorSpaces`/`colorSpace`, `printImage`, `hyphenation`, `language`, `writingDirection`,
      and any AppKit or `NSColor` call. Where one of these is a single line in a larger drawing, leave that line out
      with a comment and convert the rest; when it is the point of the example, skip. No funground name either (leave
      out with a comment, or skip when it is the point): underline and strikethrough (a drawn line may stand in),
      `tabs`, `fontVariations` named instances, text along a path, several drawings, `pages()` and `with page:`.
```
