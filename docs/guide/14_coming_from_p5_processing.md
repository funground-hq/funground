# 14. Coming from p5.js and Processing

funground borrows most of its ideas, and most of its names, from p5.js and Processing: a canvas,
a `setup()`/`draw()` loop, shapes, colour, transforms. If you already know one of those two, a
sketch usually ports across by renaming things — `createCanvas` becomes `size`, `rect` stays
`rect` — and writing the result in Python style: `snake_case` names, and every command called
through the module, as `f.something(...)`.

This chapter is a map from what you know to what funground calls it, and a list of the places
the behaviour itself changed on purpose, with the reason each time.

## Names you already know, renamed

### Canvas and window

| p5.js | Processing | funground |
|---|---|---|
| `createCanvas(w, h)` | `size(w, h)` | `f.size(w, h)` |
| `width`, `height` | `width`, `height` | `f.width`, `f.height` |
| `background(color)` | `background(color)` | `f.background(color)` |
| `frameRate(fps)` | `frameRate(fps)` | `f.size(w, h, fps=...)` or `f.run(fps=...)` — see below |

Processing already calls its canvas function `size()`, so that name should feel familiar even
coming from p5.

### Shapes

| p5.js | Processing | funground |
|---|---|---|
| `rect(x, y, w, h)` | `rect(x, y, w, h)` | `f.rect(x, y, w, h)`. The corner radius works as in p5: `f.rect(x, y, w, h, r)`, or four radii `f.rect(x, y, w, h, tl, tr, br, bl)` |
| `ellipse(x, y, w, h)` | `ellipse(x, y, w, h)` | `f.ellipse(x, y, w, h)` |
| `circle(x, y, d)` | `circle(x, y, d)` | `f.circle(x, y, d)` |
| `line(x1, y1, x2, y2)` | `line(x1, y1, x2, y2)` | `f.line(x1, y1, x2, y2)` |
| `point(x, y)` | `point(x, y)` | `f.point(x, y)` |
| `triangle(...)`, `quad(...)` | `triangle(...)`, `quad(...)` | `f.triangle(...)`, `f.quad(...)` |
| `arc(x, y, w, h, start, stop, mode)` | same | `f.arc(x, y, w, h, start, stop, mode)`, angles in degrees. `OPEN` is `"open"` (funground's default: filled up to the straight line between the ends, only the curve outlined), `PIE` is `"pie"`, `CHORD` is `"chord"`. With no mode, p5 and Processing fill a slice through the centre: for a filled arc write `"pie"` |
| `beginShape()`/`vertex()`/`endShape()` | same | `f.begin_shape()`/`f.vertex()`/`f.end_shape()`; `endShape(CLOSE)` is `f.end_shape(close=True)` |
| `bezierVertex(...)`, `curveVertex(...)` | same | `f.bezier_vertex(...)`, `f.curve_vertex(...)` |
| `spline(...)`, `splineVertex(...)`, `splinePoint(...)` (p5 2.0) | `curve(...)`, `curveVertex(...)`, `curvePoint(...)` | `f.curve(...)`, `f.curve_vertex(...)`, `f.curve_point(...)`: the same Catmull-Rom curve |

![The basic shapes](../gallery/images/shapes-01_basic_shapes.png)

### Colour

| p5.js | Processing | funground |
|---|---|---|
| `fill(...)`, `stroke(...)` | `fill(...)`, `stroke(...)` | `f.fill(...)`, `f.stroke(...)` |
| `red(c)`, `green(c)`, `blue(c)`, `alpha(c)` | same | `c.red`, `c.green`, `c.blue`, `c.alpha` |
| `noFill()`, `noStroke()` | `noFill()`, `noStroke()` | `f.no_fill()`, `f.no_stroke()` |
| `colorMode(HSB, 360, 100, 100)` | `colorMode(HSB, 360, 100, 100)` | `f.color_mode("hsb", 360, 100, 100)`; `f.hsb(...)` / `f.hsl(...)` still make a colour directly |
| `lerpColor(c1, c2, amt)` | `lerpColor(c1, c2, amt)` | `f.lerp_color(c1, c2, t)` |
| `background(gray, alpha)` | `background(gray, alpha)` | `f.background(gray, gray, gray, alpha)`; the numbers follow the colour mode, 0 to 255 by default |
| `background(img)` | `background(img)` | `f.image(img, 0, 0, f.width, f.height)` |

![Hue-based colour](../gallery/images/colour-02_hsb_and_hsl.png)

### Style

| p5.js | Processing | funground |
|---|---|---|
| `strokeWeight(n)` | `strokeWeight(n)` | `f.stroke_width(n)` |
| `strokeCap(...)`, `strokeJoin(...)` | `strokeCap(...)`, `strokeJoin(...)` | `f.stroke_cap(...)`, `f.stroke_join(...)`. The cap names differ: `SQUARE` (flat at the end) is `"butt"`, `PROJECT` (half the width past the end) is `"square"`, `ROUND` is `"round"` |
| `rectMode(...)`, `ellipseMode(...)`, `imageMode(...)` | same | `f.rect_mode(...)`, `f.ellipse_mode(...)`, `f.image_mode(...)`. Modes are lower-case words: `CORNER` is `"corner"`, `CORNERS` is `"corners"`, `CENTER` is `"center"`, `RADIUS` is `"radius"` |
| `loadShape("x.svg")`, `shape(s, x, y, w, h)` | same | `s = f.load_svg("x.svg")`, `f.image(s, x, y, w, h)`. The picture is made of the SVG's shapes, so it stays sharp at any size. `f.svg_paths("x.svg")` gives the shapes as paths. Gradients paint with their first colour; text, images, filters and masks are ignored |
| `erase(strengthFill, strengthStroke)`, `noErase()` | same | `f.erase(fill_strength, stroke_strength)`, `f.no_erase()`. Both default to 255. Removes colour, gradients, tint, blend mode, opacity and shadow from the picture; it only takes alpha away. One difference: p5 ignores `erase()` for `image()`, but here an image erases by its own alpha times the fill strength. In a PDF, erasing straight on the canvas leaves no hole; erasing a picture does |
| `tint(...)`, `noTint()` | same | `f.tint(...)`, `f.no_tint()`. Takes the same colour forms as `f.fill()`. Multiplies the colour and alpha of pictures drawn after it |
| `image(img, x, y, w, h, sx, sy, sw, sh)` | same | `f.image(g, x, y, w, h, sx, sy, sw, sh)`: the nine-argument form draws only the part `sx, sy, sw, sh` of the picture. Give all four of them or none |
| `get(x, y)`, `get(x, y, w, h)` | same | `f.get(x, y)` is a colour object, not a list. `f.get(x, y, w, h)` is a picture. Pixels are logical (pixel density 1): on a high-resolution screen `get` reads the top-left real pixel of one |
| `set(x, y, c)` | same | `f.set(x, y, c)`. Takes any colour form. Ignores fill, stroke, transform, clip, tint, opacity and blend mode. No `updatePixels()` is needed after it |
| `loadPixels()`, `pixels`, `updatePixels()` | same | `f.load_pixels()`, `f.pixels`, `f.update_pixels()`. `f.pixels` is a flat `bytearray` of red, green, blue, alpha (not premultiplied), 4 per pixel, index `(y * f.width + x) * 4`, as p5 with `pixelDensity(1)`. It is `None` until `load_pixels()`. A picture has the same: `g.pixels` |
| `filter(THRESHOLD, v)`, `filter(GRAY)`, `filter(OPAQUE)`, `filter(INVERT)`, `filter(POSTERIZE, n)`, `filter(BLUR, r)`, `filter(ERODE)`, `filter(DILATE)` | same | `f.filter("threshold", v)`, `f.filter("gray")`, and so on: the kind is a lower-case word. Works on the canvas (everything drawn so far) and on pictures: `g.filter(...)`. `"posterize"` needs its value. `"posterize"`, `"erode"` and `"dilate"` are faster with `pip install funground[extras]` |
| `img.copy()`, `img.resize(w, h)`, `img.mask(m)` | same | `g.copy()` (a new picture), `g.resize(w, h)` (a 0 for one side keeps the shape; Processing's rule), `g.mask(other)` (multiplies alpha; `other` is a picture, scaled to fit). All three are methods of a picture, not `f.` functions |
| `noSmooth()` for images | same | `f.no_smooth()` also makes `f.image()` scale pictures with the nearest pixel, so enlarged pixel art stays crisp |
| `beginClip()` … `endClip()` | `clip(x, y, w, h)` (a rectangle only) | Build the shapes as one path, `mask = f.path().circle(x, y, d).rect(x, y, w, h)` (also `.ellipse()`, `.polygon()`), then `f.clip(mask)` inside `with f.saved_state():`. The clip ends with the block |

### Transforms

| p5.js | Processing | funground |
|---|---|---|
| `translate(x, y)` | `translate(x, y)` | `f.translate(dx, dy)` |
| `rotate(angle)` | `rotate(angle)` | `f.rotate(degrees)` |
| `scale(s)` | `scale(s)` | `f.scale(s)` |
| `push()` / `pop()` | `push()` / `pop()` (or the older `pushMatrix()`/`popMatrix()`, `pushStyle()`/`popStyle()`) | `f.push()` / `f.pop()`, or `with f.saved_state():` |
| `applyMatrix(a, b, c, d, e, f)` | `applyMatrix(...)` (its 2D form) | `f.apply_matrix(a, b, c, d, e, f)` |

![saved_state](../gallery/images/transforms-02_saved_state.png)

### Text

| p5.js | Processing | funground |
|---|---|---|
| `text(str, x, y)` | `text(str, x, y)` | `f.text(message, x, y)` |
| `text(str, x, y, w, h)` | `text(str, x, y, w, h)` | `f.text_box(message, x, y, w, h)` |
| `textSize(n)` | `textSize(n)` | `f.text_size(n)` |
| `textAlign(h, v)` | `textAlign(h, v)` | `f.text_align(h, v)` |
| `textWidth(str)` | `textWidth(str)` | `f.text_width(message)` |
| `font.textBounds(str, x, y)` | (none) | `f.text_width(message)` for the width; the text size for the height |
| `textFont(font)` | `textFont(font)` | `f.text_font(font)` |
| `loadFont("x.ttf")` | `createFont("x.ttf", size)` | `f.load_font("x.ttf")`, then `f.text_font(font)` and `f.text_size(size)` |
| (none) | `createFont("Georgia", size)`, `loadFont("x.vlw")` | `f.system_font("Georgia")` for a font on this computer (it stops with an error if there is none), or `f.load_font("x.ttf")` for a font file. A .vlw file is Processing's own: use the font it was made from |
| `font.textToPoints(str, x, y, ...)` | (none) | `f.text_to_points(message, x, y, spacing=5)` |
| `textAscent()`, `textDescent()` (p5 2.0 also `fontAscent()`, `fontDescent()`) | `textAscent()`, `textDescent()` | `f.text_ascent()`, `f.text_descent()` |

`textToPoints` belongs to the font object in p5, takes the text size and a sampling option, and
spaces its points by how finely it samples the curves. funground's is a function that uses your
current font, size, style and alignment, like `f.text()`, and you give the distance between points
in pixels. The points come back as a list of `(x, y)` tuples. `f.text_path()` gives the shape itself.

![Text in boxes and columns](../gallery/images/text-03_text_box.png)

### Loop control

| p5.js | Processing | funground |
|---|---|---|
| `noLoop()` / `loop()` | `noLoop()` / `loop()` | `f.no_loop()` / `f.loop()` |
| `redraw()` | `redraw()` | `f.redraw()` |
| `frameCount` | `frameCount` | `f.frame_count` |
| `millis()` | `millis()` | `f.millis()` |

### Input

| p5.js | Processing | funground |
|---|---|---|
| `mouseX`, `mouseY` | `mouseX`, `mouseY` | `f.mouse_x`, `f.mouse_y` |
| `mouseIsPressed` | `mousePressed` (a field, not the method of the same name) | `f.is_mouse_pressed` |
| `mousePressed()` (callback) | `mousePressed()` (a method, not the field of the same name) | `f.mouse_pressed()` (callback) |
| `keyIsPressed` | `keyPressed` (field) | `f.is_key_pressed` |
| `key`, `keyCode` | `key`, `keyCode` | `f.key`, `f.key_code` |
| `LEFT_ARROW`, `ENTER`, `ESCAPE`... | `LEFT`, `ENTER`, `ESC`... | `f.key` and `f.key_down()` name keys `"left"`, `"right"`, `"up"`, `"down"`, `"space"`, `"enter"`, `"escape"`; any other key is its character |
| `createSlider(min, max, value, step)` | — (a library such as ControlP5) | `f.create_slider(low, high, value, step, label)`; read it with `slider.value()` |
| `createCheckbox(label, checked)` | — | `f.create_checkbox(label, checked)`; read it with `box.checked()` |
| `createButton(label)` then `button.mousePressed(fn)` | — | `f.create_button(label)`; ask `button.clicked()` in `draw()` |
| `createSelect()`, `createRadio()` | — | No list control. Use a slider over the choices, or one button for each choice |
| `createInput()` | — | No text box. Collect the keys yourself: in `key_pressed()`, add `f.key` to a string |
| `createP(text)`, `createDiv(text)`, `element.html(text)` | — | No page. Draw the words on the canvas with `f.text()` |
| `doubleClicked()` | `mouseClicked()` with `mouseEvent.getCount() == 2` | No double-click callback. In `mouse_pressed()`, compare `f.millis()` with the time of the last press: two presses within 400 ms make a double click |
| `touches` | — | No list of touches. On a phone the first finger is the mouse: `f.mouse_x`, `f.mouse_y` while `f.is_mouse_pressed` |

p5 puts these controls on the web page. funground puts them in a panel below the canvas, in the order
you made them, with the label and value shown. Make them in `setup()`, as in p5. You choose the
label when you make them, so there is no `position()`. Chapter 10 has an example.

### Numbers as text, and data files

Python does these itself, so funground has no names for them.

| p5.js | Processing | Python |
|---|---|---|
| `nf(n, 3)` | `nf(n, 3)` | `f"{n:03d}"`: at least 3 digits, with zeros in front |
| `nf(n, 1, 2)` | `nf(n, 1, 2)` | `f"{n:.2f}"`: 2 digits after the point |
| `nfc(n)` | `nfc(n)` | `f"{n:,}"`: commas between thousands |
| `nfp(n)` | `nfp(n)` | `f"{n:+}"`: a sign in front, `+` or `-` |
| `nfs(n)` | `nfs(n)` | `f"{n: }"`: a space in front of a positive number, so columns line up |
| `loadTable("data.csv", "csv", "header")` | `loadTable("data.csv", "header")` | `import csv`, then `rows = list(csv.DictReader(open("data.csv")))`: a list of rows, each a dictionary from column name to text |
| `loadStrings("words.txt")` | `loadStrings("words.txt")` | `lines = open("words.txt").read().splitlines()` |
| `loadJSON("data.json")` | `loadJSONObject("data.json")` | `import json`, then `data = json.load(open("data.json"))` |
| `loadXML("data.xml")` | `loadXML("data.xml")` | `import xml.etree.ElementTree as ET`, then `root = ET.parse("data.xml").getroot()` |
| `saveJSON(data, "out.json")`, `saveStrings(lines, "out.txt")` | `saveJSONObject(...)`, `saveStrings(...)` | `json.dump(data, open("out.json", "w"))`, `open("out.txt", "w").write("\n".join(lines))` |
| `storeItem("best", 10)`, `getItem("best")` | (none) | a dictionary, `saved["best"] = 10`. It is not kept when the sketch stops; to keep it, save it to a JSON file |

p5 loads files in `preload()`. In Python a file is read at once, so read it at the top of the sketch or in
`setup()`. The numbers in a CSV file come back as text: use `int()` or `float()` before you count with them.

p5's `describe()` and `textOutput()` describe the canvas to a screen reader on the web page. A funground
sketch has no page around it, so leave them out.

### Maths

| p5.js | Processing | funground |
|---|---|---|
| `map(v, a1, b1, a2, b2)` | `map(v, a1, b1, a2, b2)` | `f.map_range(v, a1, b1, a2, b2)` |
| `lerp(a, b, t)` | `lerp(a, b, t)` | `f.lerp(a, b, t)` |
| `dist(x1, y1, x2, y2)` | `dist(x1, y1, x2, y2)` | `f.distance(x1, y1, x2, y2)` |
| `constrain(v, lo, hi)` | `constrain(v, lo, hi)` | `f.constrain(v, lo, hi)` |
| `PI`, `TWO_PI`, `TAU`, `HALF_PI` | `PI`, `TWO_PI`, `TAU`, `HALF_PI` | `math.pi`, `math.tau`; funground's angles are degrees, so `rotate(TAU / 8)` is `f.rotate(45)` |

### Noise

| p5.js | Processing | funground |
|---|---|---|
| `noise(x, y, z)` | `noise(x, y, z)` | `f.noise(x, y, z)` |
| `noiseSeed(n)` | `noiseSeed(n)` | `f.noise_seed(n)` |
| `noiseDetail(lod, falloff)` | `noiseDetail(lod, falloff)` | `f.noise_detail(octaves, falloff)` |

funground's noise uses p5's own algorithm and seed generator, so the pattern from a given seed
matches p5's exactly.

### Vectors

| p5.js | Processing | funground |
|---|---|---|
| `createVector(x, y)` | `new PVector(x, y)` | `f.Vector(x, y)` |
| `v.add(w)`, `v.mult(n)`, ... | `v.add(w)`, `v.mult(n)`, ... | `v.add(w)`, `v.mult(n)`, ... — same, changes `v` in place |
| `v.cross(w)` (3D result) | `v.cross(w)` (3D result) | `v.cross(w)` — a number, see below |

### Off-screen graphics

| p5.js | Processing | funground |
|---|---|---|
| `createGraphics(w, h)` | `createGraphics(w, h)` | `f.create_graphics(w, h)` |
| draw on it directly | `pg.beginDraw()` … `pg.endDraw()` around every use | draw on it directly, no begin/end |
| `image(pg, x, y)` | `image(pg, x, y)` | `f.image(g, x, y)` |
| `pg = createGraphics(w, h)`, draw on `pg`, then `image(pg, 0, 0)` every frame | the same, with `beginDraw()`/`endDraw()` | `with f.layer("name"):` - the friendly version. The layer is the size of the canvas, keeps its drawing, and is put over the canvas for you |

![Drawing off-screen](../gallery/images/compositing-02_graphics.png)

### Saving

| p5.js | Processing | funground |
|---|---|---|
| `save(filename)` | `save(filename)` | `f.save(path)` |
| `saveCanvas("name", "jpg")` | `save("name.jpg")` | `f.save("name.png")`. funground saves PNG, PDF and SVG, not JPEG |
| `saveFrame("line-####.png")` | `saveFrame("line-####.png")` | `f.save_frames(pattern, count)` |
| `saveFrames("out", "png", seconds, fps)` | (none) | `f.save_frames("out-####.png", seconds * fps)`: you give how many frames, not how long |
| `saveGif("name", seconds)` | (none) | `f.save_gif("name.gif", seconds)`. The name must end in `.gif`. Frames are shown for 1 / frame rate; the GIF loops. Needs Pillow (`pip install funground[extras]`) or ffmpeg. For a video, `f.save_movie("name.mp4", seconds)` (needs ffmpeg) |

### Sound

| p5.js | Processing | funground |
|---|---|---|
| `loadSound("x.mp3")`, `s.play()`, `s.loop()`, `s.stop()`, `s.pause()`, `s.setVolume(v)`, `s.isPlaying()`, `s.duration()` (the p5.sound add-on) | the Sound library | `s = sound.load("x.mp3")`, then `s.play()`, `s.loop()`, `s.stop()`, `s.pause()`, `s.set_volume(v)`, `s.is_playing()`, `s.duration()`. They are methods of the sound, in snake_case. WAV, OGG or MP3. With no sound device it plays silently and keeps time |
| `createAudio("x.mp3")`, `audio.showControls()` | (the Sound library's `SoundFile`) | `s = sound.load("x.mp3")` and make your own controls: a Play and a Pause button (`f.create_button`). There is no seeking (`audio.time(t)`) |
| `new p5.Amplitude()`, `amp.getLevel()` | `Amplitude`, `analyze()` | `s.level()`: 0 to 1, how loud the sound is right now. There is no separate object: ask the sound |
| `new p5.FFT()`, `fft.analyze()` | `FFT`, `analyze()` | `s.spectrum(bands)`: a list of `bands` numbers from 0 to 1, low pitch to high, spaced evenly in pitch from 40 Hz to 16 kHz. p5 gives 1024 numbers from 0 to 255, spaced evenly in frequency |
| `new p5.Oscillator("sine")`, `osc.freq(440)`, `osc.start()` | (the Sound library's `SinOsc`) | `sound.tone(440, 2, "sine").play()`. There is no live oscillator: you make a sound of a set length first, then play it. The waves are `"sine"`, `"square"`, `"saw"`, `"triangle"` and `"noise"` (p5's `"sawtooth"` is `"saw"`) |
| `new p5.Envelope()`, `env.setADSR(...)`, `env.play(osc)` | (none) | `sound.tone(440, 1, attack=0.05, release=0.3)`. A fade in and a fade out, in seconds, built into the tone. There is no decay or sustain level |
| `midiToFreq(69)` | (none) | `sound.note_to_frequency("A4")`. You give a note name, not a MIDI number. `sound.frequency_to_note(440)` goes back |
| `new p5.AudioIn()`, `mic.start()`, `mic.getLevel()` | `AudioIn`, `Amplitude` | `mic = sound.microphone()`, `mic.start()`, `mic.level()`. The microphone also has `spectrum()` and `pitch()`, and `mic.capture(seconds)` gives the last few seconds as a sound. It is never played back. `sound.microphones()` lists the inputs |
| (none) | (none) | `sound.melody("C4 E4 G4:2")` plays a tune written as text. `sound.pluck("E3", 2)` is a plucked string. `song.pitch()` tells you the note you hear |

Chapter 16 has the details.

## Deliberate differences

These are not gaps. They are choices, and each one has a reason.

| p5 does | funground does | Why |
|---|---|---|
| `camelCase`, top-level global functions | `snake_case`, called through the module: `f.circle(...)`, or with no prefix after `from funground import *` ([Writing without `f.`](02_the_sketch.md#writing-without-f)) | Python style; the guide uses `import funground as f`, the shorter style is yours to choose |
| `createCanvas(w, h)` opens the window | `f.size(w, h)` | Same idea, funground's name |
| `map(v, a1, b1, a2, b2)` | `f.map_range(v, a1, b1, a2, b2)` | `map` is a Python built-in; a helper called `map` would hide it |
| `mouseIsPressed` is the live value; `mousePressed()` is the callback (p5 has to use two different names because JavaScript cannot tell a field from a method with the same name) | `f.is_mouse_pressed` is the live value; `f.mouse_pressed()` is the callback | Same split, `is_` prefix for the boolean |
| `rotate()` takes radians by default (`angleMode(DEGREES)` switches it) | `f.rotate()` always takes degrees | Degrees read better for most sketches; `f.radians()`/`f.degrees()` convert for `math.sin` and friends |
| The default text baseline is `BASELINE`: `(x, y)` sits text on that line, at size 12 | The default vertical anchor is the **top**: `(x, y)` is the top-left of the text, at size 20. `f.text_align(h, v)` and `f.text_size()` change them | Matches funground's top-left convention for every other shape |
| `text(str, x, y, w, h)` wraps text in a box, as part of `text()` | `f.text_box(message, x, y, w, h)` is its own function, and **returns the text that did not fit** | `text()`'s existing signature is frozen; the returned overflow lets text flow into a second box, as in DrawBot |
| `push()` / `pop()` | `f.push()` / `f.pop()`, and `with f.saved_state():` | The `with` form can never leave a `pop()` unbalanced |
| Colours are numbers per component, or a CSS string | funground takes the same: `f.fill(255, 0, 0)`, `f.fill(128)` (a grey), a name, a tuple, or a hex string, so the same colour goes into `fill`, `stroke`, `background` and `text(..., color=...)`, alpha is 0–255 unless you change `f.color_mode()`. A name or hex string is always one argument: `f.fill("red", 100)` is an error. A hex string has six or eight digits; CSS's `"rgb(...)"` and `"hsl(...)"` strings are not read, so write their numbers | One consistent way to pass any colour anywhere |
| No global opacity — you set alpha on each colour yourself | `f.opacity(0–255)` multiplies the alpha of every fill and stroke drawn after it | Borrowed from DrawBot; useful for fading a whole group of shapes |
| `v.cross(w)` returns a 3D `p5.Vector` | `v.cross(w)` returns a **number** | funground's `Vector` is 2D only; a 2D cross product is a scalar |
| A graphics buffer keeps its pixels between frames (Processing also needs `beginDraw()`/`endDraw()` around every use) | `f.create_graphics()` pictures keep their pixels between frames too, with no begin/end needed | Simpler than Processing's `PGraphics`; matches p5's `createGraphics()` |
| A p5 sketch runs in a browser tab; nothing closes it from the keyboard. A Processing sketch quits on Escape by default | **Escape** always ends a funground sketch | A teaching convenience carried over from Processing |
| `setup()`/`draw()` start running as soon as the script loads — no explicit call needed | The sketch runs only once you call `f.run()`, at the end of the file | Makes the starting point explicit, and lets a test harness or a script run several sketches in one process |
| `frameRate(fps)` both sets and reads the target rate | `f.size(w, h, fps=...)` (or `f.run(fps=...)`) sets it once, when the sketch starts; `f.frame_rate()` only reads the *measured* rate | funground's rate is fixed for the run rather than changeable mid-sketch |

## A porting walk-through

Here is a small original p5 sketch: a dot that drifts across the canvas, changing colour as it
goes, with a frame counter at the bottom.

```js
let x = 0;
let hueValue = 0;

function setup() {
  createCanvas(400, 200);
  colorMode(HSB, 360, 100, 100);
  noStroke();
}

function draw() {
  background(0, 0, 10);
  x = (x + 2) % width;
  hueValue = (hueValue + 1) % 360;
  fill(hueValue, 80, 90);
  ellipse(x, height / 2, 40, 40);
  fill(255);
  textSize(16);
  text("frame " + frameCount, 10, height - 10);
}
```

And the same sketch in funground:

```python
import funground as f

x = 0
hue_value = 0


def setup():
    f.size(400, 200)
    f.no_stroke()


def draw():
    global x, hue_value
    f.background(f.hsb(0, 0, 10))
    x = (x + 2) % f.width
    hue_value = (hue_value + 1) % 360
    f.fill(f.hsb(hue_value, 80, 90))
    f.circle(x, f.height / 2, 40)
    f.fill("white")
    f.text_size(16)
    # funground's default text anchor is the top-left, not the baseline
    f.text(f"frame {f.frame_count}", 10, f.height - 26)


f.run()
```

Every rename above is a one-for-one swap: `createCanvas` to `size`, `ellipse` to `circle`,
`colorMode(HSB, ...)` to `f.color_mode("hsb", ...)` (or `f.fill(f.hsb(h, s, b))`), `frameCount` to
`f.frame_count`, and the trailing `f.run()` that starts the sketch.

## What is not here

Some things a p5 or Processing sketch might use are not in funground. 3D and running in a
browser are not part of the first release.

Some p5 sketches ask for `WEBGL` but draw only flat shapes: no `z`, no `rotateX` or `rotateY`, no lights or
camera. Those convert to funground. A WEBGL canvas has its origin in the middle, so start `draw()` with
`f.translate(f.width / 2, f.height / 2)`.

A few other p5 names have no funground name and need none:

- A phone's motion sensors (`accelerationX`, `rotationX`, `deviceShaken()`) are not read; funground runs on a computer
  as well as a phone.
- `pixelDensity()`: funground's pixels are logical; leave it out.
- Instance mode (`new p5(sketch => ...)`): write an ordinary sketch with `setup()`, `draw()` and `f.run()`.
- A colour changed in place (`c.setRed(...)`, `c.setAlpha(...)`): keep the parts in variables and make the colour again.
- `beginShape(TRIANGLES)`, `TRIANGLE_FAN`, `QUADS` and the other modes: draw each piece with `f.triangle()` or
  `f.quad()` in a loop (`POINTS` and `LINES` with `f.point()` and `f.line()`).
- `blendMode(REPLACE)`: there is no replace mode; the normal mode is nearest.
- `blendMode(DARKEST)` and `LIGHTEST` are `f.blend_mode("darken")` and `"lighten"`.
- `blendMode(REMOVE)` is `f.erase()` before the shapes that cut away and `f.no_erase()` after.
- `textAlign(CENTER)` with one argument keeps p5's vertical alignment, the baseline: `f.text_align("center", "baseline")`.
- `text(str, x, y, w)` with only a width is `f.text_box(message, x, y, w)`. A box always starts its first line at `y`, whatever the vertical alignment.
- `p5.Vector`'s `mult()` and `div()` also take a vector; funground's take numbers, so multiply the parts yourself: `f.Vector(a.x * b.x, a.y * b.y)`.
- `displayWidth` and `displayHeight` for the canvas's size: use `f.full_screen()`.
- `colorMode(HWB)`: there is no HWB mode; turn whiteness and blackness into `f.hsb()` numbers.
- `shuffle(list)`: Python's `random.shuffle`. `f.random_seed()` does not seed Python's `random`, so a seeded
  sketch can sort instead: `items.sort(key=lambda item: f.random())`.
- `mouseWheel`'s `event.deltaX`: `mouse_wheel(delta)` gives only the up-and-down delta, positive when the wheel turns down, as in p5.
- `deltaTime` is in milliseconds; `f.delta_time` is in seconds (0.016 at 60 frames a second), so a speed per millisecond is multiplied by 1000.
- `movedX` and `movedY` are `f.mouse_x - f.pmouse_x` and `f.mouse_y - f.pmouse_y`. Pointer lock has no match.
- `createCapture(VIDEO)` is the camera: `from funground import camera`, then `camera.open()`. Size and frame-rate constraints are not taken.
- `winMouseX` and `winMouseY` are `f.mouse_x` and `f.mouse_y`; a canvas's own `cnv.mousePressed(fn)` is the sketch's `mouse_pressed()`.
- `colorMode(LCH)`, `LAB` and `OKLCH` are not colour modes here; convert the numbers to RGB yourself. `blendMode(SUBTRACT)` has no match; `ADD` is `"add"`.
- `createCanvas(windowWidth, windowHeight)`: `f.full_screen()` in `setup()`. There is no `windowResized()`.
- An inverted clip (`beginClip({invert: true})`): clip to the canvas with the shapes taken away,
  `f.path().rect(0, 0, f.width, f.height).difference(shapes)`.
- Text before any `fill()`: p5 draws it black, funground in the fill, which starts white. Call `f.fill(0)` first.
- `strokeWeight()` below 1: funground's thinnest line is `f.stroke_width(1)`.
- `p5.Vector`'s `heading()` and `angleBetween()` give radians; funground's `Vector` gives degrees.
- `p5.Vector.sub(a, b)` and the other static forms are operators here: `a - b`, `a + b`, `v * n`, `v / n`; `p5.Vector.random2D()` is `f.Vector.random_2d()`.
- p5 quietly clamps a colour number outside 0 to 255 and a stroke weight below 1; funground stops with an error that names the problem. When a number is worked out (a particle fading away), keep it in range with `f.constrain(alpha, 0, 255)`.

Some features are left out on purpose. [This list](../reference/Compared_with_p5_and_DrawBot.md#what-funground-lacks) says what, and what to use instead.

Funground can also do a few things p5 cannot: it saves PDF and SVG files with real text and layers (chapter 13), and it makes and listens to sound and music (chapters 16 and 17).

## See also

- Gallery: every area. The [Examples Gallery](../gallery/README.md) shows each feature with its code.
- Quick Reference: [9. One-page cheat sheet](../reference/Quick_Reference.md#9-one-page-cheat-sheet).
- Python messages such as `NameError` are in [When something goes wrong](errors.md#nameerror-or-attributeerror-on-an-f-name).

## Try it

1. Take a tiny p5 sketch of your own (a circle that follows the mouse) and write it again in funground.
2. List three names that changed between p5 and funground, and say which of them changed to avoid hiding a Python built-in.
3. Port the walk-through's moving dot, then change it to use `f.delta_time`.

**Next:** [15. Coming from DrawBot](15_coming_from_drawbot.md)
