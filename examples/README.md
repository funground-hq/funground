# funground examples

Every sketch here is a complete program: run it with `python <file>.py`.

| Folder | What is in it |
|---|---|
| [gallery/](gallery/) | One small sketch per feature, grouped by topic. The pictures are in the [Examples Gallery](../docs/gallery/README.md). |
| [reference/](reference/) | The sketches printed in the [Quick Reference](../docs/reference/Quick_Reference.md). |
| [studios/](studios/) | The studios of [guide chapter 19](../docs/guide/19_studios.md) written without the studio words, to compare with `gallery/studios/`. |
| [session1/](session1/) | The first-lesson sketches, from a first window to transforms and paths. |
| [make/box/](make/box/) | Three boxes made with the box library (`from funground import box`) and a kerf test to cut first, for [guide project 12](../docs/guide/projects/12_print_a_box.md). |
| [make/solid/](make/solid/) | **Needs the separate package funground-solid (E-60, D-224; `python -m pip install funground-solid`), not yet released:** six objects to 3D print made with the solid library (`from funground import solid`): a name tag, a twisted vase, a box with a lid, a noise coaster, a 1:500 massing study and a house section, and three cup sketches for the learner ladder ([docs/solid/ladder/](../docs/solid/ladder/README.md)). The six objects each save a 3MF and a picture; the pages are in [docs/solid/](../docs/solid/README.md). |
| [lessons/](lessons/) | The short sketches of the [lessons](../docs/lessons/README.md). `lessons/board/` talks to an Arduino Uno: its helper `board.py`, and `line_link`, the program for the board. |

## Licence: use them, and keep the notice on what you pass on

The example code in this folder is under the **[Mozilla Public License 2.0](LICENSE)** (MPL-2.0). The same goes for
the code in the User Guide, the lessons and the Quick Reference.

- Use it, copy it, change it, hand it in, in any project, under any licence, free or paid.
- If you share a copy of one of these files, changed or not, keep that file under the MPL, with its notice (the
  first lines of [LICENSE](LICENSE)), and let people have its source.
- **Files you write yourself are yours**, under any licence you like, even when they use or import these.

Not under the MPL:

- **The funground library itself** is under the LGPL; see the [main licence](../LICENSE).
- **The font file** `gallery/text/fonts/DejaVuSansMono.ttf` keeps the DejaVu fonts licence, which
  sits beside it.
- **The data files funground made for the examples** (`photo.jpg`, `take.gif`, `badge.svg`, `tune.wav`, `hero.png`,
  `friend.png`) are public domain (CC0): no conditions.
- **The photograph** `gallery/models/data/kumar_sangakkara_640.jpg`, by Sampath s at the English Wikipedia, from
  Wikimedia Commons, is under CC BY-SA 3.0; see its `SOURCES.md`.

## Where the examples come from

Every example was written for funground. None is copied from p5.js, Processing, DrawBot or any
other project, and that stays a rule for new examples (D-026). The check made on the existing examples is recorded in
[docs/qa/Example_Provenance.md](../docs/qa/Example_Provenance.md).
