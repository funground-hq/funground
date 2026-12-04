# funground examples

Every sketch here is a complete program: run it with `python <file>.py`.

| Folder | What is in it |
|---|---|
| [gallery/](gallery/) | One small sketch per feature, grouped by topic. The pictures are in the [Examples Gallery](../docs/gallery/README.md). |
| [reference/](reference/) | The sketches printed in the [Quick Reference](../docs/reference/Quick_Reference.md). |
| [studios/](studios/) | The studios of [guide chapter 19](../docs/guide/19_studios.md) written without the studio words, to compare with `gallery/studios/`. |
| [session1/](session1/) | The first-lesson sketches, from a first window to transforms and paths. |
| [make/box/](make/box/) | Three boxes made with the box library (`from funground import box`) and a kerf test to cut first, for [guide project 12](../docs/guide/projects/12_print_a_box.md). |
| [lessons/](lessons/) | The short sketches of the [lessons](../docs/lessons/README.md). `lessons/board/` talks to an Arduino Uno: its helper `board.py`, and `line_link`, the program for the board. |

## Licence: do anything you like with these

The example code in this folder is dedicated to the public domain under
**[CC0 1.0 Universal](LICENSE)**. The same goes for the code blocks in the User Guide and the
Quick Reference. Copy it, change it, hand it in, sell it: no conditions and no credit needed.
Your sketches are yours.

Two things are **not** CC0:

- **The funground library itself** is under the LGPL; see the [main licence](../LICENSE).
- **The font file** `gallery/text/fonts/DejaVuSansMono.ttf` keeps the DejaVu fonts licence, which
  sits beside it.

## Where the examples come from

Every example was written for funground. None is copied from p5.js, Processing, DrawBot or any
other project, and that stays a rule for new examples (D-026). The check made on the existing examples is recorded in
[docs/qa/Example_Provenance.md](../docs/qa/Example_Provenance.md).
