# funground

[![CI](https://github.com/funground-hq/funground/actions/workflows/ci.yml/badge.svg)](https://github.com/funground-hq/funground/actions/workflows/ci.yml)

**Creative coding for learners.** funground is a small Python library for drawing and animation,
in the spirit of [Processing](https://processing.org), [p5.js](https://p5js.org) and
[DrawBot](https://www.drawbot.com). You write a short Python file, run it, and a window opens with
your picture in it.

> **Status:** 0.2.0 is on PyPI, with funground-ml 0.1.0, the models library (see Install).

**Documentation:** start at the [documentation front door](https://github.com/funground-hq/funground/blob/v0.2.0/docs/README.md).

```python
import funground as f


def setup():
    f.size(640, 400)


def draw():
    f.background("white")
    f.fill("tomato")
    f.circle(f.mouse_x, f.mouse_y, 80)


f.run()
```

## Install

You need Python 3.11 or newer. The [release notes for 0.2.0](https://github.com/funground-hq/funground/blob/v0.2.0/docs/releases/0.2.0.md)
say what is new in 0.2 and what has not yet been tried by hand.

```
python -m pip install funground
```

- **Windows:** nothing else is needed.
- **macOS:** usually nothing else. If the install fails while building `pycairo`, run
  `brew install cairo pkg-config` first.
- **Linux:** install the Cairo library first, for example on Debian or Ubuntu:
  `sudo apt install libcairo2-dev pkg-config python3-dev`.

The models (a body, a hand and the person in your camera, the words you say, the sounds you make, and a model you
teach) are a second install, as they need a larger library. funground-ml 0.1.0 goes with funground 0.2:

```
python -m pip install funground-ml
```

## Learn

- [User Guide](https://github.com/funground-hq/funground/blob/v0.2.0/docs/guide/README.md): chapters from your first sketch to animation, interaction,
  text, pictures and saving your work.
- [Examples Gallery](https://github.com/funground-hq/funground/blob/v0.2.0/docs/gallery/README.md): every feature shown in a small sketch, with its picture.
- See every example in a window: `python -m funground.gallery`
- [Quick Reference](https://github.com/funground-hq/funground/blob/v0.2.0/docs/reference/Quick_Reference.md): every function on one page.
- [API reference](https://github.com/funground-hq/funground/blob/v0.2.0/docs/reference/API.md): every name, with its arguments and an example.
- [All the documentation](https://github.com/funground-hq/funground/blob/v0.2.0/docs/README.md): one page that links everything, in the order you need it.

## What it can do

Shapes, rounded corners, curves and paths, with path booleans (union, difference and more); colour,
gradients, blend modes and shadows; transforms; text with alignment, text boxes, ligatures, mixed
styles and fonts; animation and loop control; mouse and keyboard events; sliders, checkboxes and
buttons; noise and randomness; vectors; pictures, SVG drawings, pixels and filters; off-screen
graphics; the camera (draw what it sees, record a clip); sound (play a tune, read its volume, listen through the microphone, and learn with it: draw a wave and hear it, compose and save, ear training, a piano roll); and saving as PNG, PDF (with real text and several
pages), SVG, numbered frames, or an animated GIF or MP4. Text is drawn the same way on every
computer. PDF and SVG output stays sharp at any size.
With funground-ml, models that run on your own computer find a body, a hand or the person in the camera, hear words
and sounds, and learn the things you show them; nothing they see or hear leaves the computer.

## How it is built

funground draws with [Cairo](https://www.cairographics.org) and opens its window with
[pygame-ce](https://pyga.me). The project is run as a small software process: sprints with
reviews, a decision log and architecture decision records, kept by the maintainer.
To contribute, start with the [developer documentation](https://github.com/funground-hq/funground/blob/v0.2.0/docs/developer/README.md).

## Licence

funground is licensed under the **GNU Lesser General Public License, version 2.1 only**
(`LGPL-2.1-only`), the same family as p5.js, Processing's core library and pygame-ce. See
[LICENSE](https://github.com/funground-hq/funground/blob/v0.2.0/LICENSE). In short: you may use funground in any project, under any licence. If you
change funground itself and share the result, share those changes under the LGPL too.

**Example code** (the sketches in [examples/](https://github.com/funground-hq/funground/blob/main/examples/README.md)
and the code in the guide) is under the **Mozilla Public License 2.0** (`MPL-2.0`): use them in any project, under any
licence. If you share a copy of one of their files, changed or not, keep it under the MPL with its notice; files you
write yourself are yours. **The documentation** (the text and pictures of the guide and lessons) is under **Creative
Commons Attribution 4.0** (`CC BY 4.0`): share and change it, crediting funground.

funground's dependencies and the bundled DejaVu fonts **keep their own licences**. They are listed
in [THIRD_PARTY_LICENSES.md](https://github.com/funground-hq/funground/blob/v0.2.0/THIRD_PARTY_LICENSES.md).

## Credits

Where the software, sound methods, raga data, fonts and example ideas come from is in
[CREDITS.md](https://github.com/funground-hq/funground/blob/v0.2.0/CREDITS.md). funground is developed with AI assistance; [AI-USAGE.md](https://github.com/funground-hq/funground/blob/v0.2.0/AI-USAGE.md)
describes how.
