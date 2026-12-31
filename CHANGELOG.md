# Changelog

What changed in funground, newest first. Release numbers follow the
roadmap. Decisions are cited as D-nnn from the
maintainer's decision log.

## Unreleased

### New
- **Solids go to Blender and come back** (funground-solid, not yet released; names provisional). `solid.save()` writes
  several parts to one `.glb`, each with its name, colour, true size and place, and `solid.load("set.glb")` reads a
  `.glb` back as solids you can cut, check and print. Only data crosses. The `tea_set.py` example shows it.

### Fixed
- **A camera clip from a slow computer or phone played too fast.** `clip.save()` gave every frame the sketch's frame
  time, so a phone that drew 7 of 15 frames a second made a GIF about twice as fast as life. The file now plays at the
  speed it was filmed. Nothing changes where the sketch keeps up. (S-480, D-231)
- **The twisted vase example kept its 2 mm wall only on paper** (funground-solid, not yet released). Its inside began
  on the floor without the outside's twist and taper at that height, so the bumps slid past each other and the wall
  was 0.45 to 0.57 mm on one side of each bump. The new thin-wall check found it; the wall is now 1.2 to 1.5 mm, and
  a test checks every example's saved object. (FS-S-012)

## 0.2.0 — 15 December 2026

funground 0.2, from the second release candidate (0.2.0rc2) with the four word games added. Everything under 0.2.0rc2
and 0.2.0rc1 below is in it. Its [release notes](docs/releases/0.2.0.md) say what is new in 0.2 and what has not yet
been tried by hand. **funground-ml 0.1.0**, the models library, goes to PyPI with it and needs funground 0.2
(`funground>=0.2,<0.3`); `ml.doodle_shape()` is still marked provisional in it (D-214), so its shapes and scores may
change in a later release. `pip install funground` and `pip install funground-ml` now find these versions without
naming them.

### New
- **Four word games.** *One clue*, *Odd one out*, *Meaning dials* (with an optional Arduino Uno) and *Meaning steps* are
  new gallery projects that play with how close words are in meaning, with ConceptNet Numberbatch word numbers
  (CC BY-SA 4.0) that are downloaded once and kept in `data/`. (S-427)

## 0.2.0rc2 — 10 December 2026 (release candidate)

The second release candidate for 0.2, and the first on PyPI: 0.2.0rc1 was tagged on 27 November but never published
(D-179), so this candidate brings everything below, back to 0.1.0. The items under 0.2.0rc1 headed *in the last weeks
before the candidate* came after its tag and are first released here. Its [release notes](docs/releases/0.2.0rc2.md)
say what has not yet been tried by hand. **funground-ml 0.1.0rc1** goes to PyPI with it (D-214), and needs this
version or later.

### New
- **Name a doodle.** `ml.doodle(picture)` says which of 15 things a drawing is (apple, clock, ladder, spider and 11
  more), on a computer and in Play, with a small model funground trained on 52,500 Quick, Draw! drawings (CC BY 4.0;
  1.5 MB, downloaded once, in Play only after you agree). The gallery's *Guess my doodle*, *Doodle cards* (a card game with three levels) and *Three small apples* are games built on it.
  (S-414, contract ML9, D-207)
- **Name a shape.** `ml.doodle_shape(picture)` says which of 9 simple shapes a
  drawing is: circle, square, triangle, line, star, diamond, zigzag, squiggle or rectangle, with a second small model funground
  trained on Quick, Draw! drawings (CC BY 4.0). The gallery's *Shapes and rules* names each shape with it, and your rules, in
  plain Python, say what the shapes make together. (Spike 39, contract ML10)
- **See what the doodle model saw.** The Guess from `ml.doodle()` and `ml.doodle_shape()` has `guess.drawing`: your
  drawing made 28 x 28 pixels, exactly as the model read it, as a picture to show with `f.image()` (dark ink on white).
  *Doodle cards* shows it beside the model's scores. (Spike 39, contracts ML8 to ML10)
- **New licences for the examples and the documentation (D-206).** The example code (`examples/`, and the code in the
  guide, lessons and Quick Reference) is under the Mozilla Public License 2.0 instead of CC0: use it in any work, and
  a shared copy of one of its files keeps the MPL. The documentation's text and pictures are under CC BY 4.0
  (`docs/LICENSE`): credit funground. Copies taken before this change stay CC0. The library stays LGPL-2.1-only.

### Not listed before
These shipped after the 0.2.0rc1 tag and were not in this changelog:

- **The box library** (S-409, D-199, contract BX1 to BX6): `from funground import box` makes a box from its size and
  material, with faces you can mark, holes, engraving, lids and hinges; guide project 14 uses it. A kerf test piece
  comes first, as the first box cut was too tight.
- **DXF for a laser cutter** (S-346, D-175, contract D6): `f.save("box.dxf")` and `picture.save("part.dxf")` write a
  DXF file (R12, in millimetres) for a laser cutter. Every stroked line is cut, on a layer named after
  its stroke colour; a dashed line keeps its dashes; the width of a line is not kept; a shape that is filled and not
  stroked is written as its outline.
- **Learn to code** (D-201, S-400, S-401): fifteen short lessons in `docs/lessons/code/`, each with its own sketch, from
  your first sketch to your own function, the mouse, keys and putting it all together.
- **The API reference in pages** (S-348, S-349): one page for each section and each class in `docs/reference/api/`,
  and every example a whole sketch you can run.
- **Lemon or orange?** You against two machines: a game for the start of the *Lemon or orange* series.

### Changed
- **The colour arguments, explained with examples** (S-426): the reference for `background`, `fill`, `stroke`, `tint`,
  `set` and `set_pixel` shows each way to write a colour with an example, and the message for a name followed by numbers
  names the function you called (`f.stroke() takes more than one argument only for numbers`).

### Fixed
- **The sound names' licence** (D-163): the 521 names `ml.sound` gives are from the AudioSet ontology under CC BY-SA 4.0,
  not CC BY 4.0 as 0.2.0rc1 said. They stay in their own file.
- **A WAV shorter than one sample is refused** (S-353) with a plain message, on the desktop and in Play, instead of
  stopping Python on Linux.

## 0.2.0rc1 — 27 November 2026 (release candidate)

The release candidate for 0.2 (D-176). Its [release notes](docs/releases/0.2.0rc1.md) say what has not yet been tried
by hand. funground-ml is published with 0.2.0, not with this candidate.

A smooth start (E-35): editors suggest what to type, and the first chapter shows where things are. The camera and
the models, with projects that use them (E-52).

### Added in the last weeks before the candidate
- **The stick figure from your own photo** (S-319, D-162). Gallery `models-01` uses `my_photo.jpg` (or `.png`,
  `.jpeg`, or a drawing as `.svg`) beside the sketch, draws the figure over it and alone beside it, and saves the figure
  as a see-through PNG. An **All 33 points** box adds the face, hands and feet.
- **Six pose projects** (S-320): gallery `models-07` to `models-13` (go live, show the numbers, change the costume,
  leave trails, the body as an instrument, teach with numbers, teach with a pose card). They use buttons, not keys, so
  they work on a phone, and a photo stands in when there is no camera.
- **The cut-out puppet** (S-321, S-324, D-171): gallery `models-14` to `models-18`. Mark the joints of a drawing (tap a
  dot to pick it up), a puppet that moves as your reflection, record a dance, replay it on any drawing, and print it as
  a flip book on A4. `puppet.py` beside them cuts ten bones from a drawing; Save writes the joints and the dance as
  JSON files. The puppet's arms stretch to the length of yours.
- **How sure the pose model is of each point** (S-328, D-165): `body.scores`. Examples 01 and 07 draw a bone faint
  when the model guessed one of its ends.
- **Fingers** (S-330): a box in `models-07` and `models-15` that finds one hand with `ml.hand()` and uses its wrist,
  more exact than the pose model's.
- **A box for a laser cutter** (S-263, E-40, D-169): gallery `projects-10` makes six faces with fingers that lock
  together, at true size in mm, with the kerf allowed for and your name engraved; guide project 12 explains it. Not yet
  cut on a real machine.
- **Talk to a board** (S-404): four lessons with an Arduino Uno, in `docs/lessons/board/`, with pictures of the board
  and of each wiring. A click switches the board's light; two wires, a push button and a pencil-line knob change the
  sketch. In Play on a computer, or with pyserial. The cardboard puppet with servos (guide project 12), never run on
  real hardware, leaves the guide.
- **Controls in Play** (S-329): the panel of sliders and buttons shows below the canvas and answers taps, as on the
  desktop.
- **The models' licences** (S-327): `THIRD_PARTY_LICENSES.md` lists the models funground-ml downloads, who made them,
  and the limits their makers set.

### Changed in the last weeks before the candidate
- **A camera picture keeps its shape** (S-312, D-154). A frame of another shape than `width` x `height` is cut evenly
  from its long sides, then scaled, so a face is not squeezed.
- **A body in a camera is followed and steadied** (S-328), as MediaPipe does: the points shake less from frame to frame.
  A photo gives the same answers as before.
- **A picture drawn many times is stored once in a PDF or SVG** (S-321, S-339, D-173). A flip-book page went from
  2.5 MB to 48 KB.
- **An example may import a helper beside it** (S-321): a file without a number, such as `puppet.py`, is copied with
  the examples that use it.

### Fixed in the last weeks before the candidate
- **Saving a PDF of pictures no longer crashes Python in Play** (S-339, D-173). Example 18's flip book could stop
  Python in the browser; 25 saves in a row now work.
- **A camera another program holds no longer stops the sketch on Windows.** It prints one line and is never ready, as
  when the browser is refused the camera; example 07 then uses its photo.

### Fixed
- **A sound file reads the same in Play as on your computer** (S-259, D-135). A WAV file that was not at 44 100 Hz sounded
  duller in Play: a 4 kHz note lost a fifth of its size. It now has the same samples on both, so `ml.sound` gives the same answers.
  Such a file takes longer to load in Play: about 3.6 s for 20 s of sound on a slow laptop. Sound on the desktop does not change.
- **`ml.words` no longer runs on repeating itself** (S-257, D-131). In noise the model could say one word again and again. It now
  stops, and keeps the words before the repeat. A word really said four times or more in a row comes back once.
- **`f.arc` no longer hangs on a huge or infinite angle, and nan or inf no longer reach a saved file** (S-253, found by spike 20).
  `translate`, `rotate`, `scale`, the shears, `apply_matrix`, `linear_gradient`, `radial_gradient`, `stroke_dash`, `circle`, `ellipse`
  and `arc` now refuse them with a sentence, where before they could make a PDF or SVG that would not open, or stall. Ordinary
  numbers draw exactly as before.
- **Stopping a microphone can no longer freeze a sketch** (S-251, D-128). `mic.stop()`, `mic.close()`, or Python tidying
  up a microphone that was still listening, could freeze the whole program, and only closing it from outside ended it.
  It now stops safely. A microphone is also let go when the sketch ends, as its documentation always said.
- **A long recording no longer fills the memory** (S-255). `f.save_gif` and `f.save_movie` keep frames in a temporary file
  while recording, so the length of an MP4 is limited by the disk. A GIF made with Pillow still uses some memory for each
  frame, but much less than it did. The saved files are the same as before.

### Changed
- **nan and infinity get one plain sentence** (S-256, D-130). For example `f.rotate(): angle came out as "not a number" (nan), so it
  cannot be used. Check how angle was worked out.`
- **Layers cost little when they are not changing** (S-258, S-267, D-134). A layer that has not changed for a few
  frames keeps only the part that holds pixels, and showing a layer no longer copies it. A new layer each
  frame at 400 x 300 used about 293 MB over 300 frames and now uses about 8 MB, and the last of those frames
  is about six times quicker. What you see and what you save do not change.
- **Sound and the music of India are libraries** (S-246, D-120, D-123, ADR-007). The 24 names `f.tone`, `f.note`,
  `f.pluck`, `f.drone`, `f.melody`, `f.sequence`, `f.mix`, `f.chord_notes`, `f.note_to_frequency`,
  `f.frequency_to_note`, `f.microphone`, `f.microphones`, `f.draw_wave`, `f.draw_spectrum`, `f.draw_pitch_line`,
  `f.spectrogram`, `f.create_sound`, `f.load_sound`, `f.raga`, `f.ragas`, `f.match_ragas`, `f.tala`, `f.tala_info`
  and `f.talas` moved. Write `from funground import sound` (or `sangeet`) and call `sound.note(...)`,
  `sangeet.raga(...)`. Two spellings changed: `f.create_sound` is `sound.create`, and `f.load_sound` is `sound.load`.
  Everything else keeps its name, arguments and meaning. `f` has 186 names. There is no alias: calling a moved name on
  `f` raises one plain sentence that says which import line and which call to write, for example "f.note() has moved
  to the sound library: add `from funground import sound` and write sound.note()." Sketches from 0.1 that make sound
  need those two changes.
- **The camera is a library** (S-247, D-120, D-123, ADR-007). The camera is new in 0.2, so no released sketch uses
  it, but notes and lessons written during 0.2 do. `f.camera(name=None)` is `camera.open(name=None)`, `f.cameras()` is
  `camera.names()` and `f.load_clip(path)` is `camera.load_clip(path)`. Write `from funground import camera`, then
  `cam = camera.open()`. Name the camera object `cam`, not `camera`. The arguments and meaning are the same. `f` has 183
  names. Calling an old name on `f` raises one plain sentence that names the new call: an `AttributeError` before the
  import line, and a `TypeError` after it (the library can be called, only to say this).

### Added
- **funground-ml 0.1.0, the models library, is released with 0.2** (D-127). `python -m pip install funground-ml` gives
  `ml.pose`, `ml.hand`, `ml.person`, `ml.words`, `ml.sound`, `ml.teach` and `ml.guess`, described below. Each funground-ml
  release works with one funground minor version (D-152): 0.1.0 needs funground 0.2. When funground 0.3 comes, so does
  a funground-ml for it.
- **Teach a model** (S-235, D-145 to D-148, contract ML8). `ml.teach("thumbs up", cam)` keeps the camera's picture as one
  example of that name; `ml.guess(cam)` gives the name you taught that a new picture is most like, as a Guess with `.name`,
  `.score` (0 to 1, how sure) and, with `k=2` or more, `.next`. Teach at least two names and 5 or more pictures of each, and a
  name such as "nothing" for what the camera sees when nothing you care about is there. A list or a dict teaches many at once.
  The picture model is MobileNetV4-small (10 MB, the default) or DINOv2-small (`model="dinov2"`, 24 MB). For a camera the
  answer comes beside your sketch, so `draw()` never waits. What you taught lasts while the sketch runs; nothing is saved
  and no picture leaves your computer. Gallery example `models-06`; guide chapter 20, "Teach a model".
- **You can see a model loading** (S-307, D-149). While a model downloads or starts, the window's title says so
  ("Downloading the hand model: 3 of 8 MB", "Starting the hand model") and the window keeps answering; the old title comes
  back when the model is ready. In Play the status line says the same.
- **The guide chapter on models** (S-236): what a model is, what it learnt from, why it can be wrong, and what stays on
  your computer, with a section for each model.
- **Editors know what the models give back** (S-299, S-300). `completions.json` says that `ml.pose` gives a Body, `ml.hand`
  a Hand, `ml.words` Words, `ml.sound` a Heard and `ml.guess` a Guess, and lists their members, and those of Gradient,
  Raga and Tala, so `b = ml.pose(cam)` then `b.` lists the points. Every entry also has its section of the reference, a
  rank (how many examples use it, most used first), plain words and kinds of argument (an angle, a colour, a range), for
  editors and the blocks view.
- **Tidy the cut-out and edit its outline** (S-245, D-115, contract P12 and P13). `me.remove_background(empty, tidy=True)` and `me.remove_color(color, tidy=True)` keep one connected part, the largest, and fill its holes with the picture's own colours. `at=(x, y)` keeps the part that has that point in it. `me.outline(points=80)` gives the border of the visible part as a list of `(x, y)` points spread evenly along it, for `f.path().polygon()`, the mouse and `f.clip()`. Nothing changes unless you ask. Gallery example `images-11`.
- **A font that is loaded and never chosen is reported** (S-244). When a sketch loads a font, draws text and never passes the font to `f.text_font()` (or uses it in any other way), funground prints one line when the run ends, such as "Lora was loaded but never chosen: add f.text_font(...) to use it". It is the same on the desktop and in Play. No new names.
- **The name of a sound** (S-250, D-126, D-129). `ml.sound(mic)` listens to your microphone and gives the name of the sound it hears, such as `"Dog"`, `"Whistling"` or `"Speech"`: a Heard with `.name`, `.score`, `.next` (up to four more guesses, each a Heard) and `.is_new`, or `None` when it is quiet or the model is not sure. It hears the last second and gives a new answer about twice a second, beside your sketch, so `draw()` never waits. Give it a sound instead (`mic.capture(3)` or `sound.load(...)`, up to 30 seconds) and it names the whole sound. It often gives a broad name and can be wrong; the next guesses help. The first call downloads the sound model (16 MB, YAMNet by Google), once, and keeps it in `models/` beside your sketch. The sound names are from the AudioSet ontology by Google (CC BY-SA 4.0). Nothing you record leaves the computer. There is a guide section, a gallery example and a Quick Reference row. The same sketch runs in Play once the page runs the model. No new dependency.
- **Words from a microphone** (S-234, D-126). `ml.words(mic)` listens to your microphone and gives the words it heard, in English: a Words with `.text`, `.score` and `.is_new`, or `None` before the first. It cuts what it hears into phrases and works on each beside your sketch, so `draw()` never waits; the words appear a moment after you stop speaking. Give it a sound instead (`mic.capture(3)` or `sound.load(...)`, up to 30 seconds) and it gives the words in that. The first call downloads the words model (42 MB), once, and keeps it in `models/` beside your sketch. Nothing you say leaves the computer. There is a guide section, a gallery example and a Quick Reference row. The same sketch runs in Play once the page runs the model. No new dependency.
- **The person's outline** (S-233, D-125). `ml.person(source)` gives a new picture of your camera or a picture in which everything that is not the person is see-through, with a soft edge: `f.image(ml.person(cam), 0, 0)` over a background of your own. The model is under 1 MB and runs on your own computer. The same sketch runs in Play.
- **The models library** (S-232, D-125, ADR-007). A body and a hand in your camera or a picture, found on your own computer: `from funground import ml`, then `ml.pose(source)` gives a body with 33 named points and `ml.hand(source)` gives a hand with 21, each point an `f.Vector` in pixels, or `None` if no one is there. It is a separate install: `python -m pip install funground-ml`. The first call downloads the model it needs (about 18 MB for the body, 8 MB for the hand), once. Nothing the camera sees leaves the computer. It works in Play too, where the answer can be one frame behind. There is a guide chapter ([Models: your body and your hands](docs/guide/20_models.md)), two gallery examples and a Quick Reference row. **New dependency:** `onnxruntime`, in `funground-ml` only, not in the core.
- **Editors know funground** (S-130, S-195): the package is typed (`py.typed`, a literal `__all__`, typed live
  values), so VS Code lists every function with its arguments after `f.`, knows `f.width` is a number and accepts the
  star style. `funground/completions.json`, generated with the API reference, gives the same list (names, arguments,
  a sentence, option words, colours) to the Play editor and other editors.
- **`f.COLORS` and `f.CONSTANTS`** (S-174, D-103): names that an editor can list. `f.COLORS.TOMATO` is the word
  `"tomato"`, one name for each of the 665 named colours. `f.CONSTANTS.ALIGN.CENTER` is the word `"center"`, in 18
  groups (`ALIGN`, `BLEND`, `MODE`, `STYLE`, `CAP`, `JOIN`, `CURSOR`, `FILTER`, `WAVE`, `PAGE` and more). They are
  the same in `from funground import *` (`COLORS.TOMATO`), read-only, and iterable (`list(f.COLORS)`), and a
  misspelt name says "Did you mean ...?". Strings still work everywhere, so no sketch changes. The option
  parameters (`text_align`, `blend_mode`, `rect_mode`, ...) are typed with `Literal` words, so an editor underlines
  `f.text_align("centre")`. `completions.json` lists the members.
- **Where things are** (S-199): chapter 1 explains the canvas (the origin at the top left, x to the right, y down,
  `f.width` and `f.height`, the centre, what falls outside), with two new gallery examples, `basics-05` (a labelled
  map of the canvas) and `basics-06` (the mouse's x and y, live).
- **Colour schemes** (gallery `colour-06`): the same random shapes in four schemes chosen from your own colour lists;
  the colour chapter says why picking from all 665 names gives a muddle.

- **Fonts from the web** (S-230, D-119, contract T11): `f.load_font()` and `f.text_font()` take the address of a font
  file where they take a path. The first run downloads it and keeps a copy in `fonts/` beside the sketch, with
  `sources.json` saying where it came from, so the next run works offline. A `github.com` address works as copied.
  `f.load_font("Lora", provider=f.CONSTANTS.PROVIDERS.GOOGLE_FONTS, weight=700)` finds a Google Fonts family by name
  (`f.CONSTANTS` has a 19th group, `PROVIDERS`). `f.keep()` records each web font's address. Gallery example
  `text-14`. The browser host can supply the download (`Session(fetch_url=...)`).

### Changed
- **A `.woff` font now draws** (S-230): it loaded before but drew empty boxes. A `.woff2` font is refused with a plain
  sentence that says to use the `.ttf`.
- **`f.random_choice()` takes anything that can be listed**, such as `f.COLORS` or a set, and `f.random()` given
  something that is not a number says to use `random_choice` (found trying `f.random(f.COLORS)` in Play).
- **The developer install is visible to editors** (S-198): `pip install -e ".[dev]" --config-settings
  editable_mode=compat`; chapter 1 says how to choose the interpreter in VS Code, chapter 2 how to silence the
  star-import warning.

## 0.1.0 — 20 October 2026

The first full release, after the alpha. New since then: a course, pages for AI assistants, upper bounds on library
versions and a fix for `f.run(fps)`. The parts not yet tried by hand are in the
[release notes](docs/releases/0.1.0.md).

### Fixed
- **A saved SVG keeps its background** (S-249, found by the book spike): `f.background()` in an opaque colour is
  written as a plain fill, not a mask and filter group, so `f.load_svg()` and other programs no longer show it black.
- **`f.run(fps=...)` works** (maintainer's report, 13 Oct): `f.size()` in `setup()` no longer resets the rate to 60, so
  `run()`'s rate wins as the contract says (R3); in the browser, frames are now paced to the rate instead of
  following the display's refresh.

### Changed
- **Library versions have upper bounds** (D-100): each dependency may update up to its next major version,
  where breaking changes usually come (`pycairo>=1.27,<2` and so on). Each release publishes the exact versions it
  was tested with (`tested-versions.txt` on the GitHub Release), for a school that wants to install exactly those.

### Added
- **A course: Creative practice with funground** (S-194): eleven lessons in looking and making, from
  composition, weight and colour to type, covers, poster systems, motion, interaction and generative work, ending
  in a small visual world of the learner's own; with runnable sketches, rendered pictures, assignments and
  downloads. In `docs/course/` and on the website under Learn.
- **Pages for AI assistants** (S-129): `llms.txt` holds the rules that differ from p5 and DrawBot, with a
  tested sketch, script and star-import example; `llms-full.txt` adds the whole API reference. Both are
  at the root of the repository and installed with the package, generated by
  `tools/make_api_reference.py` and kept current by the tests. `AGENTS.md` is for AI agents that change
  funground itself.

## 0.1.0a1 — 12 October 2026 (alpha)

The first public release, as an **alpha**: the known problems and the parts not yet tried by hand
are listed in the [release notes](docs/releases/0.1.0a1.md) (D-094). It starts from *playground* v0.5, a small teaching wrapper around
pygame-ce that was never published.

### Renamed
- The library is now **funground**: `pip install funground`, `import funground as f` (D-020).
- `PlaygroundWarning` and `PlaygroundError` are `FungroundWarning` and `FungroundError`.
- Environment variables are `FUNGROUND_*`, for example `FUNGROUND_HEADLESS=1`.

### Changed from v0.5
- **A single number is a grey, not a packed colour.** `fill(0xFF0000FF)` is no longer a colour; use
  `"0xFF0000"` or a tuple (D-032).
- **Drawing is done by Cairo** and is anti-aliased. Fractional coordinates are honoured (D-005).
- **The fourth colour value (alpha) now works**: translucent fills and strokes (D-003).
- **Strokes are centred on the shape's edge**, with round ends and corners by default (D-004).
- **Text uses the bundled DejaVu Sans font** and looks the same on every computer.
  `text_size(n)` is an n-pixel em, so text is about 1.4 times larger than in v0.5 (D-012).
- **`mouse_pressed` is now `is_mouse_pressed`**, because `mouse_pressed()` is a callback you can
  define (D-016). The old name gives an error that names the new one.
- **Crisp on scaled displays**: coordinates are logical pixels, rendering is at full resolution.

### Added
- **Ground** (S-132, D-069): `f.size()` takes a page name (`f.size("A4", landscape=True)`) and
  `margin=`. `f.ground` and `f.ground.content` give the canvas and the area inside the margins.
  `f.grid(cols, rows, gutter=0, area=None)` divides an area into cells, and `f.mm()` and `f.inch()`
  convert to funground units.
- **Areas and grids** (S-132 part 4, contract G1, D-073):
  - `f.area(x, y, w, h)` makes an area, a rectangle kept as a value, with `left`, `top`, `right`, `bottom`, `width`, `height`, `cx` and `cy`. `area.inset(...)` gives a smaller one (a negative inset a bigger one), and `area.grid(...)` divides it. `f.ground`, `f.ground.content` and every grid cell are areas.
  - **Changed: `f.grid()` returns a Grid, not a list.** A Grid still works like the list did: `for`, `len()`, `g[0]`, `g[-1]` and slices (which give a list). It adds `g.cell(col, row)` (from 0), `g.span(col, row, cols, rows)` (one area over several cells, gutters included), `g.column_count`, `g.row_count`, `g.columns`, `g.rows`, `g.area` and `g.gutter`. Wrong cells and spans are errors that name the valid range.
  - **Changed: a cell no longer has `x`, `y`, `w` and `h`.** Use `left`, `top`, `width` and `height`, the same names as every area.
  - `g.show()` draws thin guide lines for the grid in the window only. They are left out of saved files, `f.keep()` and pixels, and the drawing state does not change. `g.show(in_files=True)` draws them as ordinary lines (contract G2).
- **Play** (S-132 parts 3 and 4, contracts E1 and E2, D-071, D-073): exploring and keeping versions.
  - `f.variations(fn, gap=[...])` draws a labelled contact sheet of a drawing for each value, or each pair of values. One parameter makes a row while every picture stays readable, otherwise a grid; `columns=` chooses. Every cell has the same scale, the same random seed and its own clean style. It returns the versions as `(values, mark)` pairs.
  - `f.keep(note, pdf=False, **settings)` saves the picture, a copy of the sketch and a JSON record (the note, the settings, the controls, the random and noise seeds, the fonts and files used) in a numbered `studio` folder. In an animated sketch it keeps the next frame drawn, and the record is that frame's.
  - Every run records a random seed, and a noise seed when noise is used. A seed you give is kept exactly. A recorded seed makes funground's randomness repeatable; it does not make every sketch reproducible.
- **Marks:** a drawing kept as a value, to place as often as you like (S-132, contract K1–K3, D-069, D-070).
  - `with f.mark() as m:` records the drawing in the block instead of drawing it. Each part keeps its own style. The block starts from the current style and no transform, and leaves the transform, style and clip exactly as they were, even after an error. A layer, controls, saving and pixel calls inside the block are errors.
  - `f.mark(path, fill=..., stroke=..., stroke_width=...)` makes a mark from a path, and `f.mark("file.svg")` from an SVG file's shapes, with the file's colours.
  - `m.place(x, y, scale=, rotate=, opacity=, anchor=, width=, height=, style=)` draws it: on the canvas, in a layer, or inside another mark. `anchor` places it by a point of its bounds (`"center"`, `"bottom-left"` and so on). `width` and `height` size it to fit, keeping its shape. `opacity` fades it as one piece. `style="current"` draws it with the current fill and stroke instead of its own, for silhouettes and outlines.
  - `m.bounds()`, `m.width`, `m.height` and `m.is_empty` measure it. A finished mark cannot be changed.
  - Marks stay vector: sharp on screen at any scale, and real shapes and text in PDF and SVG files.
- **Projects:** a new gallery area and guide chapter 18 with project capstones, each in three stages (make it work, make it yours, make it shine) and with challenge cards. The first two are the event poster series (a layered, multi-page PDF with real text, plus SVGs) and the rangoli and mandala generator (controls, path booleans, hsb palettes, SVG and PDF for print or laser cutting) (S-117, D-063). The last two are the raga explorer (pick a raga, hear its aroha and avaroha over a drone with reverb, see each swara light on a ladder, sing it back against the ladder with a gated, folded, smoothed pitch line, then see your swara histogram and the top three `match_ragas` results, with an honest note that it compares notes only) and a voice-controlled bird game (loudness flies the bird, with a room-quiet calibration, a space-bar fallback, gates, collisions, a score and sound effects) (S-117 part 2, D-063).
- **Layers:** `with f.layer("sky"):` draws on a named, see-through picture the size of the canvas; the layers are put over the canvas in the order they were first made, and each keeps its drawing from frame to frame. `f.hide_layer(name)` and `f.show_layer(name)` switch one off and on. PNG, `f.get()` and the window include the layers; a PDF or SVG draws each layer as shapes (named layers in those files come with S-096) (S-095, contract F16, D-053).
- **Layers in PDF and SVG files:** each layer is a real, named layer. In a PDF it is an optional content group, listed in the Layers panel of Acrobat, Illustrator and browsers; in an SVG it is an Inkscape layer group (`inkscape:groupmode="layer"`), which Inkscape and Illustrator show as a layer. A hidden layer is in the file, switched off (`/OFF` in a PDF, `display:none` in an SVG). Text in a layer is still real PDF text. Sketches without layers write exactly the same files as before (S-096, contract F16, D-053).
- **GIF and MP4:** a script saves every page as a frame with `f.save("x.gif")` or `f.save("x.mp4")`; `f.frame_duration(seconds)` sets how long a page and the pages after it are shown. An animated sketch records itself with `f.save_gif(path, seconds)` or `f.save_movie(path, seconds)`. A GIF is written with Pillow (`pip install funground[extras]`) or ffmpeg; an MP4 needs ffmpeg on the PATH, and the error says how to install it (S-100, contract M1, D-048; how ffmpeg is supplied is D-045).
- **Controls:** `f.create_slider(low, high, value=None, step=None, label=None)`, `f.create_checkbox(label, checked=False)` and `f.create_button(label)` make a slider, a tick box and a button in a panel below the canvas. Read them with `slider.value()`, `box.checked()` and `button.clicked()`; `slider.value(v)` and `box.checked(b)` set them. The panel is not part of the canvas, so it is not in the size, saves, pixels or the mouse position, and clicks on it do not reach the sketch's mouse callbacks. Make controls in `setup()`, not in `draw()` or in a script (S-101, D-047).
- **Hide and show controls:** every control has `visible()` and `visible(flag)`, like `value()` and `checked()`. A hidden control is not drawn, cannot be pressed, dragged or clicked, and keeps its value. Its row stays blank, so the panel keeps its height. `visible()` works in `draw()` (S-127, D-067).
- **Path shapes and booleans:** a path from `f.path()` gets `rect`, `ellipse`, `circle` and `polygon`, and `union`, `intersection`, `difference`, `xor` (also `|`, `&`, `-`, `^`) and `remove_overlap`, each giving a new path (S-086). **New dependency:** `skia-pathops`, a small Skia library, now installs with funground (D-037, ADR-005).
- **Path outlines, queries and moves:** a path gets `expand_stroke` (cap, join, miter limit and dash, open lines too), `bounds`, `contains`, `translate`, `scale`, `rotate` and `copy` (S-087).
- **Sound:** `f.load_sound(path)` reads a WAV, OGG or MP3 file and returns a sound with `play()`, `loop()`, `stop()`, `pause()`, `set_volume()`, `is_playing()` and `duration()`. `level()` (loudness) and `spectrum(bands)` (strength by pitch, from a built-in FFT) let a sketch follow the music. With no sound device a sound plays silently and keeps time, so a sketch behaves the same (S-098, S-099, contract A1, A2, D-046).
- **Making sound:** you can now make sound as well as play it, with no new dependency (everything is computed in plain Python before it plays; D-055, D-056, ADR-006, contract A3).
  - `f.create_sound(samples)` makes a sound from a list of numbers, and `sound.samples()` gives them back, so a wave can be drawn.
  - `f.tone()` and `f.note()` make sine, square, saw, triangle or noise tones with a fade in and out. `f.pluck()` is a plucked string.
  - `f.melody()` plays a tune written as text, with rests, chords and beats. With `sa=` it reads sargam, in equal or just tuning.
  - `f.sequence()` and `f.mix()` join sounds, `sound.pan()` moves a sound between the speakers (loaded sounds too) and `sound.save()` writes a WAV file.
  - `sound.pitch()` tells you the note of a single voice, and `f.note_to_frequency()` and `f.frequency_to_note()` convert both ways.
- **Microphone:** `f.microphone()` listens to the computer's microphone (`f.microphones()` lists them). `mic.start()`, `mic.stop()` and `mic.is_listening()` control it; `mic.level()`, `mic.spectrum()` and `mic.pitch()` work as on a sound; `mic.capture(seconds)` returns the last few seconds (up to 10) as a sound. It is never played back. No microphone, or no permission, is a plain `RuntimeError`; headless it is silent. Needs pygame-ce 2.5 or newer (S-108, D-058, contract A4).
- **Rhythm and harmony:** `sound.onsets()` (times where notes begin), `sound.tempo()` (60 to 200 beats a minute, or `None`), `sound.beats()` and `sound.key()` ("G major", "E minor") look at a whole sound, work it out once, and take a few seconds for a three-minute song. `sound.is_onset()`, `sound.chroma()` (twelve note-name strengths) and `sound.chord()` ("C", "Am", "G7", "Fmaj7", "Bdim", or `None`) work at the playing position, and on a microphone for what it heard last. `f.chord_notes(name)` lists a chord's notes. Two gallery examples in a new Music area: tap along to the beat, and see a chord (S-112, S-113, contract A5, A6, D-061).
- **Ragas and talas:** a small built-in table of 13 Hindustani ragas (`f.ragas()`, `f.raga(name)`: thaat, swaras, aroha, avaroha, pakad, vadi, samvadi, time) and six talas (`f.talas()`, `f.tala_info(name)`: beats, vibhag, tali, khali, sam, bols), every fact checked against published sources cited in the data. `f.drone(sa, seconds, pattern)` is a tanpura-like drone; `f.tala(name, tempo, cycles)` plays a theka with simple drum sounds; `f.melody` gains meend (`S~G`) and kan (`(R)G`). `sound.tonic()` and `sound.swara_histogram(sa)` (also on a microphone) listen for Sa and the swaras, and `f.match_ragas(histogram)` ranks the table's ragas by their notes: a learning aid, not a recogniser. Guide chapter 17 (S-115, D-057, D-062, contract A8).
- **Learning with sound:** four more examples in the Music area: draw a wave and hear it (drag points, `create_sound`, `draw_spectrum`), compose and save (a clickable grid, `melody`, `mix`, reverb, WAV and PDF poster), ear training (swaras and intervals, by click, key or singing, with a score and streak) and a piano roll of a tune written in code (with `draw_pitch_line` laid over it). Guide chapter 16 has a section on them (S-114, D-056).
- **Drawing sound:** four ready-made views, each drawn into a box with the current fill, stroke and transform, so they work in layers and stay vector in PDF and SVG. `f.draw_wave(source, x, y, w, h)` draws a sound (all of it, with a line where it is playing), a microphone (the last half second) or a list of numbers; `f.draw_spectrum(source, x, y, w, h, bands=32)` draws the spectrum bars; `f.draw_pitch_line(source, x, y, w, h, seconds=5, low="C3", high="C6", sa=None)` draws a scrolling pitch line with labelled note (or swara) guides and gaps where there is no pitch; `f.spectrogram(sound, width, height)` returns a picture with time across, pitch up and loudness as brightness of the current fill. A new "Music" area in the gallery has two examples (S-111, contract A7, D-061).
- **Font collections:** `f.load_font(path, face=0)` reads `.ttc` and `.otc` files, which hold several fonts. `face` is a number or a style name, like `face="Bold"`. `f.system_font()` now looks inside collections too, so `f.system_font("Nirmala UI")` finds Windows' Telugu, Tamil, Bengali and Kannada font, and `f.system_font("Nirmala UI Bold")` finds a style. PDF and SVG files embed the face that was used as one font. Guide chapter 6 has a recipe for scripts your font does not have (S-119, contract T11 and T18).
- **Sound quality:** made sounds are more pleasant by default, still in plain Python (S-118, D-064, contract A9, which amends A3).
  - **Headroom:** `tone`, `note`, `pluck`, `melody` and `drone` are made at `volume=0.5`, so a few sounds can play together without clipping. `f.mix()` now has a soft limiter: a quiet sum is unchanged, a loud one never passes 0.9 (it used to be scaled down to 1). Talas peak at 0.5 too.
  - **Clean waves:** square, saw and triangle are built from their overtones up to just below half the sample rate, so high notes no longer alias into buzz. A new `wave="soft"` (a few gently falling overtones, like a recorder) is the default for `f.melody()`.
  - **Envelope:** `tone` and `note` gain `decay` and `sustain` beside `attack` and `release`, on smooth exponential curves (defaults 0.01 s, 0.15 s, 0.7 and 0.15 s; the release was 0.05 s). Melody notes are legato: each note's release rings on over the next note, so a melody that ends on a note is 0.15 s longer than its beats.
  - **Pluck:** the burst that starts the string is low-pass filtered, so it sounds warmer (the drone already used a softer burst; both now share the code).
  - **Reverb:** `sound.reverb(amount=0.3)` returns the sound in a room, from 0 (dry) to 1 (a large hall), with up to 1.5 s of added ring.
  - The gallery's sound and music examples are retuned (levels, voices, reverb), and the visualiser's `tune.wav` is remade at 44 100 Hz.
- **SVG files:** `f.load_svg(path)` reads an SVG file into a picture made of its shapes, so it stays sharp at any size and stays vector in a saved PDF or SVG; `f.svg_paths(path)` gives the shapes as paths, for booleans and clips. Paths, basic shapes, groups, `<use>`, transforms, colours with opacity, strokes, dashes and `fill-rule` are read; gradients paint with their first colour; text, images, filters and masks are ignored (S-092, contract P11). **New dependency:** `svgelements`, a small pure-Python SVG reader, now installs with funground (D-041).
- **Rounded corners:** `f.rect(x, y, w, h, *radii)` and `f.square(x, y, size, *radii)` take one radius for all corners, or four in p5's order (top-left, top-right, bottom-right, bottom-left); the path builder's `rect` takes them too (S-089). This is an approved change to the v0.5 `rect` signature (D-040): calls without a radius draw exactly as before.
- **Letters as a path:** `f.text_path(message, x, y)` returns the outlines of the text as a path, set exactly like `f.text()`, so you can cut them out of a shape, outline them, fill them with a gradient or clip with them (S-088).
- **Text as points:** `f.text_to_points(message, x, y, spacing=5)` returns `(x, y)` points along the outlines of the text, one every `spacing` pixels, for dotted and particle looks (D-050).
- **Font information:** `f.current_font()` returns the font text is set in; `font.family()`, `font.style()`, `font.variations()`, `font.features()` and `font.contains(text)` answer questions about it (D-050).
- **Letters your font does not have:** when the current font lacks a character, funground draws it from another font: the ones you give to `f.text_fallback(*fonts)`, then three bundled Noto fonts (Noto Emoji for emoji, Noto Sans Symbols 2, Noto Sans Devanagari for Hindi), on the same baseline. `f.text_fallback(None)` turns it off, and `f.system_font(name)` finds an installed font by family name. Emoji are drawn in one colour. Text the font can already draw is unchanged. PDF text embeds one font subset for each font used (S-102, contract T18, D-052). **The package grows by about 1.8 MB** for the three SIL Open Font License fonts, whose licence text ships beside them.
- **Tracking, OpenType features, variable fonts:** `f.text_tracking(pixels)` adds space after every letter, `f.text_features(liga=False)` turns OpenType features on or off, and `f.font_variations(wght=700)` sets a variable font's axes. They apply to `f.text`, `f.text_box`, `f.text_width` and `f.text_path`, and a saved state and a picture each keep their own (S-090).
- **Real text in PDFs:** every PDF funground saves (`f.save("x.pdf")`, a document of several pages,
  a picture's `g.save("x.pdf")`, and pictures drawn into any of these) holds its text as real text
  that can be selected, searched and copied. Each font used is put into the file once, as a subset
  of the letters used, and the page looks the same as before. A font that forbids being put in a
  file is still saved as letter shapes. Text-heavy PDFs are about
  ten times smaller (S-094). **New dependency:** `pypdf`, a small pure-Python PDF library, now
  installs with funground (D-043).
- **Live text in SVG files:** every SVG funground saves holds its text as live text, one `<text>`
  per line, that Illustrator, Inkscape and browsers can edit. It names each font by family, with
  bold and italic, so those programs draw it in the installed font: install funground's fonts (the
  `fonts` folder in the package) to edit with the same look. Letters from fallback fonts are
  `<tspan>`s with their own font. Colour, gradient, opacity, tracking, OpenType features and
  variations carry over, and text in a layer stays in its layer. For browsers, a subset of each
  font is embedded as an `@font-face` (left out for a font that forbids embedding). The program
  that opens the file spaces the text itself, so spacing can differ slightly. Erased text and text
  shadows stay shapes. A text-heavy SVG is about fifty times smaller; SVGs without text are
  unchanged (S-097, contract T19, D-059).
- **Text as shapes in a PDF or SVG:** `f.save("poster_final.svg", text="shapes")` and
  `picture.save(path, text="shapes")` draw every letter as a vector shape, so the file looks the
  same on every computer and needs no font. The default, `text="live"`, is real text in a PDF and
  live, editable text in an SVG. It applies to every page, picture and layer in the file; layers
  stay layers. PNG, GIF and MP4 ignore it; any other value is a `ValueError`. The guide gives the
  rule for handoffs: save one copy live to edit and one as shapes to share (S-116, contract T20,
  D-060).
- **Mixed styles in one text:** `f.FormattedString()` holds runs of text, and `append(text, size=, style=, color=, font=, tracking=, features=, variations=)` gives a run its own look; settings left out follow the drawing state. `f.text`, `f.text_box`, `f.text_width` and `f.text_path` take one, a line is as tall as its tallest run, and `f.text_box` returns the overflow as a FormattedString (S-091).
- **Full screen in scripts:** `f.full_screen()` at the top of a script makes the canvas the screen's size, and `f.show()` shows it full screen (S-085).
- **Pages:** in a script, `f.new_page()` starts a new page (a size, or a name such as `"A5"`);
  `f.page_count()` counts them and `f.page_size("A4")` gives a name's size. `f.save("x.pdf")` writes
  every page into one PDF, PNG and SVG write `x_1.png`, `x_2.png`, …, and `f.show()` turns pages with
  the arrow keys (S-084).
- **Pixels:** `f.get(x, y)` reads a colour, `f.get(x, y, w, h)` copies a region into a new picture,
  `f.set(x, y, color)` writes one pixel, and `f.load_pixels()`, `f.pixels` and `f.update_pixels()`
  read and write them all at once, as in p5 (pixel density 1; also on pictures). Reading sees the
  drawing so far, this frame included.
- **Copy, resize, mask and filters:** `g.copy()`, `g.resize(w, h)` (a 0 keeps the shape) and
  `g.mask(other)` change pictures; `f.filter(kind, value)` and `g.filter(...)` apply `"threshold"`,
  `"gray"`, `"opaque"`, `"invert"`, `"blur"`, `"posterize"`, `"erode"` or `"dilate"` to the canvas or
  a picture. `pip install funground[extras]` makes `"posterize"`, `"erode"` and `"dilate"` faster;
  the results are the same without it.
- **Crisp pixel art:** under `f.no_smooth()`, `f.image()` scales pictures with the nearest pixel.
- **Erasing:** `f.erase(fill_strength, stroke_strength)` makes everything drawn after it remove what
  is under it, instead of painting; `f.no_erase()` stops it. Cut holes in a picture (also on `g.erase`).
  A PDF cannot show a hole cut straight in the canvas; a hole in a picture works (D-051).
- **Tint and parts of a picture:** `f.tint(color)` / `f.no_tint()` multiply the colour and alpha of
  pictures drawn with `f.image()`, and `f.image(picture, x, y, w, h, sx, sy, sw, sh)` draws only a
  part of a picture, as in p5 (also on `g.image`).
- **Gallery browser:** `python -m funground.gallery` browses every example by topic, with its
  picture, description and code, and runs it in its own window. It is itself a funground app.
  The examples, their data files and pictures now ship inside the package (D-049), so it works after
  a plain install. Press **C** (or the Copy button) to copy an example and its data into the current
  folder; it never overwrites (a taken name becomes `_2`). `--list` prints the examples with no
  window. In a checkout `python tools/gallery_browser.py` still works (S-103).
  Each run has its own temporary folder; when an example saves a file, the browser says where (and prints it), and **O** (or the Folder button) opens it.
- **Scripts:** a file can be a script instead of an animated sketch: no `draw()`, no `f.run()`.
  `f.size()` makes a canvas with no window, `f.save()` writes at once, and the new `f.show()` opens a
  window to look at it. A file that mixes the two styles gets a clear error, and a program that has
  a `draw()` but never calls `f.run()` gets a one-line hint when it ends (D-029).
- **Shapes:** `square`, `triangle`, `quad`, `polygon`, `arc`; `begin_shape` … `end_shape` with
  `vertex`, `bezier_vertex`, `quadratic_vertex`, `curve_vertex`, contours for holes; `bezier`,
  `curve` and their point and tangent helpers; reusable paths with `path()` and `draw_path`.
- **Clipping:** `clip`, `no_clip`. **Transparent canvas:** `clear`.
- **Strokes:** `stroke_cap`, `stroke_join`, `miter_limit`, `stroke_dash`, `no_dash`;
  `no_smooth` / `smooth` for pixel art.
- **Colour mode:** `color_mode(mode, max1, max2, max3, max_alpha)` as in p5, with modes `"rgb"`,
  `"hsb"` and `"hsl"`; `color_mode("rgb", 1)` reads DrawBot's 0–1 colours (D-031).
- **Separate colour numbers:** `fill(255, 0, 0)`, `stroke(128)`, `background(30, 30, 60)` work as well as
  tuples, read in the current colour mode (D-032).
- **Grey numbers:** one number is a grey and two are a grey and an opacity, as in p5:
  `fill(128)`, `fill(128, 100)` (D-032).
- **Colour:** `hsb`, `hsl`, `color` objects, `lerp_color`; `linear_gradient` and
  `radial_gradient`, usable wherever a colour goes; `blend_mode`, `opacity`, `shadow`.
- **Transforms:** `translate`, `rotate` (degrees), `scale`, `shear_x`, `shear_y`, `apply_matrix`,
  `reset_matrix`; `push` / `pop` and `with f.saved_state():`.
- **Text:** `text_width`, `text_align`, `text_ascent`, `text_descent`, several lines with
  `text_leading`, `text_box` with word wrap and overflow, `load_font`, `text_font`, `text_style`
  with bundled bold and italic.
- **Animation and time:** `no_loop`, `loop`, `redraw`, `is_looping`, `exit`, `millis`,
  `frame_rate`, `second` … `year`; `run(max_frames=n)`.
- **Input:** callbacks `mouse_pressed`, `mouse_released`, `mouse_moved`, `mouse_dragged`,
  `mouse_clicked`, `mouse_wheel`, `key_pressed`, `key_released`, `key_typed`; live values
  `pmouse_x`, `pmouse_y`, `mouse_button`, `key`, `key_code`, `is_key_pressed`.
- **Maths and randomness:** `map_range`, `lerp`, `norm`, `mag`, `radians`, `degrees`,
  `random_seed`, `random_gaussian`, `random_choice`, `noise` (the same values as p5.js),
  `noise_seed`, `noise_detail`, `Vector`.
- **Drawing modes:** `rect_mode`, `ellipse_mode` and `image_mode` place shapes and pictures by their corner, opposite corners, centre or radius, as in p5.js. The defaults are unchanged (D-030).
- **Off-screen pictures:** `create_graphics` and `image`.
- **Image files:** `load_image` reads PNG, JPEG, GIF, BMP and TGA files into a picture. Phone photos are turned the right way up (ADR-004).
- **Saving:** `save` to PNG, PDF or SVG; `save_frames` for numbered frames; PDF and SVG output is
  true vector.
- **Window:** `resize_canvas`, `full_screen`, `cursor`, `no_cursor`.
- **Running without a window:** `FUNGROUND_HEADLESS=1`.
- **Teaching material:** a [User Guide](docs/guide/README.md), an
  [Examples Gallery](docs/gallery/README.md) with an example for every function, and a Quick
  Reference.

### Added: the browser, print and the shorter style
- **funground in the browser** (S-136, S-137, S-152, S-156, S-157): the same sketches run on the
  website's Play page and beside github.dev, with sound and the microphone. `funground.web.Session`
  is the host API.
- **Print-ready output** (S-162 to S-166, S-170): `f.save("poster.pdf", bleed=f.mm(3), marks=True)`
  adds a bleed and crop marks; `f.save("poster.png", dpi=300)` draws at print resolution;
  `f.cmyk(c, m, y, k)` gives colours that a PDF keeps as exact printing inks, and RGB in a PDF is
  tagged as sRGB.
- **Typography** (S-159 to S-162, S-171, S-181): justified text boxes and hyphenation at soft hyphens;
  `f.text_on_path()`; `f.fit_text_size()` for headlines that fill a width or a box; fractional text
  sizes. A text box fits its lines by leading, as DrawBot and InDesign do.
- **Writing without `f.`** (S-176, D-088): `from funground import *` gives every name without the
  prefix; `width`, `mouse_x` and the other live values stay current; a file with `draw()` and no
  `run()` runs anyway. `set`, `filter`, `exit` and `random` are left out of the star import, so
  Python's own stay; use `set_pixel`, `apply_filter`, `stop` and `random_number`.
- **A script that never shows its drawing says so** (S-180), and the API reference explains every
  option word, such as each blend mode (S-179).
- **Guide project 9, generative posters** (S-182): the design ideas behind a poster series, built
  on an A3 page in four stages.
- Faster drawing of styles, colours, vectors and glyphs (S-144 to S-147, S-154).

### Licence
- funground is LGPL-2.1-only (D-025, D-084). Example code is CC0 (D-026). Dependencies keep their own
  licences; see [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

### Known problems and untested parts
- See the [release notes](docs/releases/0.1.0a1.md): the automatic tests are not all green on
  GitHub's computers, and macOS and Linux desktops, SVG text in Illustrator and Inkscape and the
  raga data have not been checked by hand.
