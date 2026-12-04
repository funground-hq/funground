# Example provenance

## What is claimed

Every example in funground is original to this project, and every example is published
under the MPL-2.0 (CC0 before 5 December 2026) — see `examples/LICENSE`, D-026 and D-206. That is only honest if the
examples really are our own written expression. This page states where they came from
and how that claim was checked.

- `examples/gallery/*` and `examples/reference/*` — written for funground in Sprints
  4–6, from the feature each one shows, not from a sketch seen elsewhere.
- `examples/session1/01_first_sketch.py` to `14_paths.py` — written to follow the v0.5
  Quick Reference (`docs/reference/Quick_Reference.md`), which was
  itself written by a different AI assistant at the maintainer's direction (see
  `AI-USAGE.md`). They are learner code and never change to make a test pass.
- `examples/hello_visual.py` — comes from the v0.5 package, the same origin as the
  Session-1 sketches.
- The Python code blocks in `docs/guide/*.md` — written alongside the guide chapters,
  Sprint 6. `docs/guide/15_coming_from_drawbot.md` also contains one block that is
  explicitly presented, in the surrounding prose, as DrawBot's own syntax (a "porting
  walk-through": DrawBot code, then the funground translation next to it) rather than
  as an original funground example. It is still a `python`/`py` fence in that file, so
  the tool checked it like everything else; see its row in the results table below.
  **Resolved by the main session, 30 Sept 2026:** that snippet (and the p5.js snippet in
  chapter 14) is ours too. It was written for the guide in DrawBot's (or p5's) syntax to show
  what porting looks like, not taken from their documentation. Function names are not
  copyrightable, so the snippets are original and licensed like the rest.
- **The check catches real copies.** As a control, a DrawBot example and a Processing example
  were copied verbatim from the corpora and checked as if they were ours: both were flagged.

The ideas and traditions the examples build on (which this check cannot see) are credited in the
[ideas table in CREDITS.md](../../CREDITS.md#ideas-the-examples-build-on).

## How it was checked

`tools/check_originality.py` compares our example code against a corpus of files from
well-known creative-coding collections. Because most of those collections are
JavaScript or Java and ours is Python, it does not compare raw text; it compares four
normalised fingerprints:

- **Calls** — the ordered sequence of called function/method names, camelCase folded to
  snake_case, any receiver dropped. Scored by 5-gram containment (the share of our
  5-grams found in the other file).
- **Numbers** — the ordered numeric literals from the code itself (not comments or
  strings), ignoring 0, 1, 2 and common canvas sizes. Scored by 4-gram containment.
- **Words** — the words in comments and string literals, lower-cased. Scored by the
  longest common contiguous run; eight or more words in a row is treated as a strong
  signal on its own.
- **Identifiers** — the set of user-chosen names, excluding API names and very common
  words (`x`, `y`, `setup`, `draw`, `width`, …). Scored by Jaccard similarity.

A pair is flagged when a combined score (weighted: numbers and words most heavily,
then calls, then identifiers) crosses 0.55, or when one strong signal is convincing on
its own: a long run of matching words (8+), a decent share of matching calls *and*
numbers together, or a strong run of matching numbers *and* calls together. Calls
alone never flag a pair, however long the run: this corpus's sketches all draw with
the same small vocabulary (`background`, `fill`, `circle`, `rect`, …), so on a corpus
of nearly 3,000 files a run of six or more matching call names turns up by chance —
that was observed directly while tuning the tool (see `tools/check_originality.py`'s
module docstring and the comment beside `compare()`) and is why calls only corroborate
a match rather than deciding it. The thresholds were tuned against
`tests/test_check_originality.py`: a faithful translation is flagged, the same
translation with names and comments changed (but calls and numbers kept) is still
flagged, and two sketches that only share `setup`/`draw`/`background`/`circle` are not.

## The corpora

Fetched with `python tools/check_originality.py --fetch DIR` into
`C:\Projects\funground-corpora` (outside this repository), 65 MB in total. Shallow,
sparse clones; the commit compared is recorded in `corpora.json` in that folder.

| Corpus | URL | Commit | Files compared | Licence |
|---|---|---|---|---|
| p5.js-website examples | https://github.com/processing/p5.js-website | `424ac4127451` | 287 | MIT (repository LICENSE) |
| p5.js reference (`@example` code in `src/`) | https://github.com/processing/p5.js | `5c627cd70aa9` | 1441 | LGPL-2.1-or-later (repository LICENSE) |
| Processing examples | https://github.com/processing/processing-examples | `b10c9e9a05a0` | 315 | Public domain (Reas/Fry/Shiffman), or the credited author's own copyright, per the repository's README |
| DrawBot examples and docs | https://github.com/typemytype/drawbot | `71cff6df68ff` | 19 | BSD (`license.txt`) |
| py5 examples | https://github.com/py5coding/py5examples | `a74bc6fd76ca` | 3 | MIT (LICENSE) |
| p5 (Python package) examples | https://github.com/p5py/p5 | `ae80091506f3` | 56 | GPL-3.0 (LICENSE) |
| pygame-ce examples | https://github.com/pygame-community/pygame-ce | `6f9951101660` | 49 | Public domain (README.rst: "the programs in the examples subdirectory") |
| Nature of Code examples (Processing) | https://github.com/nature-of-code/noc-examples-processing | `c7ff604faf9e` | 533 | MIT (repository LICENSE) |
| Nature of Code examples (p5.js) | https://github.com/nature-of-code/noc-examples-p5.js-archived | `98cbd0def444` | 271 | MIT (repository LICENSE) |

The p5.js `src/` comparison splits each function's JSDoc `@example` sections into
their own small unit, rather than treating the whole source file (which concatenates
hundreds of tiny examples) as one; otherwise the shared reference-example idiom
(`createCanvas`/`background`/`fill`/`rect`/`describe`) produces long "common runs" by
coincidence rather than by copying. py5's current example collection is mostly Jupyter
notebooks, which this tool does not parse, so its comparison is thin (3 files); this is
noted here rather than worked around.

## Results

Checked 30 September 2026. 103 of our examples (66 `.py` files under `examples/`, plus
37 Python fenced blocks in `docs/guide/*.md`) compared against 2,974 corpus files.
**Zero pairs were flagged.**

### The five highest-scoring pairs that were not flagged

All five score well below the flagging threshold (0.55) and share no calls and no
numbers with their closest corpus file — only a short run of ordinary words. Judgement:
independently-written description of the same idea, not a copy or translation.

| Our example | Closest corpus file | calls | numbers | words run | identifiers | combined |
|---|---|---|---|---|---|---|
| `examples/session1/13_transforms.py` | p5.js `src/core/transform.js` (`@example`) | 0.00 | 0.00 | 5 | 0.09 | 0.20 |
| `examples/reference/05_text.py` | p5.js `src/math/calculation.js` (`@example`) | 0.00 | 0.00 | 5 | 0.08 | 0.20 |
| `examples/reference/02_shapes.py` | p5.js `src/core/helpers.js` | 0.00 | 0.00 | 5 | 0.07 | 0.20 |
| `examples/reference/10_transforms.py` | p5.js `src/core/transform.js` (`@example`) | 0.00 | 0.00 | 5 | 0.04 | 0.19 |
| `examples/gallery/lines/03_pixel_art.py` | p5.js-website `penrose_tiles.js` example | 0.00 | 0.00 | 5 | 0.04 | 0.19 |

- `13_transforms.py` / `transform.js`: the shared five words are "a little more each
  frame" — an ordinary phrase for describing a value that changes slowly. No shared
  calls, no shared numbers.
- `05_text.py` / `calculation.js`: the shared five words are "the top left of the" —
  again an ordinary phrase, here describing where a coordinate is measured from.
- `02_shapes.py` / `helpers.js`: "the top left corner" plus one more word — the standard
  way to describe `rect()`'s anchor point in this domain; every corpus that documents
  `rect()` says something close to this.
- `10_transforms.py` / `transform.js`: "the origin is now at" — the standard phrase for
  describing what `translate()` does.
- `03_pixel_art.py` / `penrose_tiles.js`: the "run" here is the single letter `x`
  repeated five times — not a meaningful word match at all, just an artefact of `x`
  being a common short token in both files' comments. Not a real signal.

None of these are the same written expression; they are independent descriptions of
the same small, standard vocabulary that every creative-coding tutorial uses for these
ideas (top-left anchors, translated origins, slow change).

### Later additions

- **S-110, 3 October 2026.** `examples/gallery/sound/02_write_a_tune.py` and
  `03_sargam_over_a_drone.py` were checked on their own against the same 2,974 corpus files.
  Nothing was flagged (combined score 0.16 each, no shared calls or numbers). Both were
  written from the sound features they show (`melody`, `mix`, `pluck`, `pitch`).
- **S-121, 5 October 2026.** The four new projects in `examples/gallery/projects/`
  (`05_typographic_portrait.py`, `06_kinetic_type.py`, `07_scratch_card.py`,
  `08_flow_field_print.py`) were checked on their own against the same corpora. Nothing was flagged.
  The highest combined scores were 0.19 (05, against a p5.js `@example`), 0.16 (06, against the
  p5.js-website `Springs.js`), 0.16 (07) and 0.19 (08).
- **S-132, 7 October 2026.** The six studios in `examples/gallery/studios/` and their six versions
  without the studio words in `examples/studios/` (also printed in `docs/guide/19_studios.md`) were
  checked on their own against the same corpora. Nothing was flagged. The highest combined scores
  were 0.19 (`03_rhythm_before.py`, against a p5.js-website example) and 0.17
  (`06_poster_series_before.py`); the rest scored 0.12 to 0.16, with no shared calls and at most 0.04
  shared numbers. They were written from the project's own studio list;
  the ideas they build on (Design By Numbers, the typographic grid, Gestalt proximity) are credited
  in CREDITS.md.

## Limits, stated honestly

- This check only ever compares against the nine collections listed above. It cannot
  see the whole web, books, videos or any collection not fetched here.
- It detects matching **written expression** — the same calls, in the same order, with
  the same numbers or wording — not a matching **idea**. Two people can write a
  bouncing ball, a noise-driven line, or a mover with velocity and gravity,
  independently, and this tool will not flag that; nor should it.
- AI-written code can echo patterns from its training data in ways a comparison
  against a finite, named corpus cannot rule out. This check is evidence, not proof.
- The corpus itself is imperfect: py5's public examples today are mostly notebooks,
  which are not parsed; some collections (p5 Python package, DrawBot) are small.

## How to repeat it

```
python tools/check_originality.py --fetch C:\Projects\funground-corpora
python tools/check_originality.py --report docs/qa/originality_report.md \
    --corpus C:\Projects\funground-corpora\p5.js-website \
    --corpus C:\Projects\funground-corpora\p5.js \
    --corpus C:\Projects\funground-corpora\processing-examples \
    --corpus C:\Projects\funground-corpora\drawbot \
    --corpus C:\Projects\funground-corpora\py5examples \
    --corpus C:\Projects\funground-corpora\p5 \
    --corpus C:\Projects\funground-corpora\pygame-ce \
    --corpus C:\Projects\funground-corpora\noc-examples-processing \
    --corpus C:\Projects\funground-corpora\noc-examples-p5.js-archived
```

The first command clones the pinned corpora (see `CORPORA` in
`tools/check_originality.py`) outside the repository and records their commit hashes.
The second checks every example against them and writes the results table.

## Creative practice with funground (the course) — 13 October 2026

The 12 sketches in examples/course/ are original CC0 examples written to demonstrate composition, spacing, visual weight and hierarchy. The lesson images are rendered from them. The course's 9 Python code blocks and the 12 downloadable sketches were checked against 2,955 corpus units; no pairs were flagged. [Results and corpus revisions](Creative_Course_Originality.md).

## Course completion — 13 October 2026

Lessons 3–11 add 25 original CC0 sketches. The completed course contains 37 scripts and 19 fenced Python examples, checked against 2,955 corpus units with no pairs flagged. The course now has 35 rendered PNG outputs and one GIF. [Current results](Creative_Course_Originality.md).

## Basics 05 and 06 (S-199) — 14 October 2026

`examples/gallery/basics/05_where_things_are.py` (a labelled map of the canvas) and `06_mouse_position.py` (the
mouse's x and y, live) are original CC0 examples written for chapter 1. `tools/check_originality.py` against the
2,974 corpus files in `C:\Projects\funground-corpora`: nothing flagged (highest combined scores 0.20 and 0.24).

## Colour 06, colour schemes — 14 October 2026

`examples/gallery/colour/06_colour_schemes.py` (the same random shapes in four colour schemes, chosen from the
learner's own lists) is an original CC0 example written after the maintainer asked for one. `tools/check_originality.py`
against the 2,974 corpus files in `C:\Projects\funground-corpora`: nothing flagged (highest combined score 0.16).

## Motion 02, sparks that fade — 15 October 2026

`examples/gallery/motion/02_fading_sparks.py` (a class for one spark and a list of them; new sparks each frame, old
ones fading by age) is an original CC0 example written after the maintainer asked for one. `tools/check_originality.py`
against the 2,974 corpus files in `C:\Projects\funground-corpora`: nothing flagged (highest combined score 0.16).

## Images 06 and 07, the camera (S-172) — 16 October 2026

`examples/gallery/images/06_mirror_of_dots.py` (a grid of dots sized by the brightness of `cam.picture().get(x, y)`) and
`07_photo_booth.py` (a key records a three-second clip and saves it as a GIF) are original CC0 examples written for the
camera feature. Both show a photo when there is no camera. `tools/check_originality.py` against the 2,974 corpus files in
`C:\Projects\funground-corpora`: nothing flagged (highest combined score 0.16 for each).

## Projects 09, blow the words away — 16 October 2026

`examples/gallery/projects/09_blow_the_words_away.py` (story S-173, D-105) is an original CC0 example. **Inspiration:**
an animated GIF the maintainer shared on 11 October 2026, in which rings of letters around a mouth scatter with a breath.
Only the idea was taken: the maintainer asked for a different form (a cloud of words that drifts and fades like fog,
around a spot the learner places), and the code was written from funground's camera, microphone, noise and gradient
features. The GIF's source is to be linked here and in the example when the maintainer gives it.
`tools/check_originality.py` against the 2,974 corpus files in `C:\Projects\funground-corpora`: nothing flagged
(highest combined score 0.16).

## Images 08, play a take — 17 October 2026

`examples/gallery/images/08_play_a_take.py` (story S-220: a clip loaded with `f.load_clip`, scrubbed with the mouse and
played at any speed, backwards too) and its sample `data/take.gif`, drawn by `data/make_take.py` (a paper boat rocking
under a moving sun), are original CC0 work. `tools/check_originality.py` against the 2,974 corpus files in
`C:\Projects\funground-corpora`: nothing flagged.

## Images 09, you as a line drawing — 17 October 2026

`examples/gallery/images/09_line_drawing.py` (story S-224: the camera through `filter("edges")`, with lines on black
or on paper) is an original CC0 example. `tools/check_originality.py` against the 2,974 corpus files in `C:\Projects\funground-corpora`:
nothing flagged.

## From pixels to marks, steps 1 to 6 — 18 October 2026

`examples/gallery/pixels/01_a_grid_of_colours.py` to `06_palette_and_gif.py` and the guide project
`docs/guide/projects/10_pixels_to_marks.md` (story S-223, D-110) are original CC0 work, written from the idea after
the maintainer shared the p5.js tutorial "Chatting with/about Code" (Sarah Ciston, Emily Martinez, Minne Atairu),
which builds a webcam halftone. Only the idea (sampling a grid, a mark sized by brightness) was taken, as the
originality rule allows; the tutorial is credited in the guide as further reading. `tools/check_originality.py`
against the 2,974 corpus files in `C:\Projects\funground-corpora`: nothing flagged. The sample photo is `images/data/photo.jpg`, copied.

## Images 10, in front of a picture — 19 October 2026

`examples/gallery/images/10_in_front_of_a_picture.py` (story S-218, D-106: `remove_background` with an empty room,
and a drawn figure when there is no camera) is an original CC0 example, written from the feature. `tools/check_originality.py`
against the 2,974 corpus files in `C:\Projects\funground-corpora`: nothing flagged. The background is `images/data/photo.jpg`, copied.

## Images 11, drag the outline - 2 November 2026

`examples/gallery/images/11_drag_the_outline.py` (story S-245, D-115: `tidy=True` and `outline()`) is an original CC0 example, written from the feature. It has the same idea as the spike's `outline_editor.py` (our own work) but a new scene and new code. `tools/check_originality.py` against the 2,974 corpus files in `C:\Projectsunground-corpora`: nothing flagged (combined 0.16). The scene is drawn in code; no file is copied.

## Moving the paper, steps 1 to 8 — 27 October 2026

`examples/gallery/paper/01_where_is_zero.py` to `08_the_flower.py`, the guide project
`docs/guide/projects/11_moving_the_paper.md` and its exercises (story S-237) are original CC0 work. They grew from the
maintainer's own flower sketches of 23 to 27 October (a fan of `rotate(1)`, then petals from -90 to 90 with and
without `push()` and `pop()`, and in CORNER mode), whose surprises became steps 4, 6 and 7. The `axes()` helper and
the "move the paper, not the shape" framing are written for funground. `tools/check_originality.py` against the
corpus files in `C:\Projects\funground-corpora`: nothing flagged.

`examples/gallery/text/14_font_from_the_web.py` (story S-230) is original CC0 work: a short poster written from the feature it shows, `f.load_font()` given a web address. `tools/check_originality.py` against the corpus files in `C:\Projects\funground-corpora`: nothing flagged (closest file `src\friendly_errors\fes_core.js`, combined 0.16). Beside it, `fonts/Lora[wght].ttf` is Lora, downloaded by the sketch from google/fonts under the SIL Open Font License; `fonts/OFL.txt` is that licence and `fonts/sources.json` records the address.

## A box from a laser cutter — 21 November 2026

`examples/gallery/projects/10_finger_box.py` and the guide project `docs/guide/projects/13_finger_box.md` (story S-263,
D-169) are original CC0 work, written for funground from the idea of a finger-jointed box. Finger joints are an old
woodworking joint, and box makers for laser cutters exist; none was read or used. The panels are built in a way of our
own: each is its middle joined with `|` to the border pieces it owns, an edge's pieces go to the higher-ranked panel
by parity, and a corner square to the highest of the three panels that meet there. `tools/check_originality.py`
against the corpus files in `C:\Projects\funground-corpora`: nothing flagged (closest combined score 0.17).

## Talk to a board — 3 December 2026

The board lessons (`docs/lessons/board/`, story S-404), their sketches and helper in `examples/lessons/board/`
(`01_hello.py` to `04_knob.py`, `board.py`, `line_link/line_link.ino`) and their pictures
(`tools/make_board_images.py`) are original CC0 work, written for funground. The text-line protocol (HELLO, LED, READ,
WIRE) is our own. Blinking a light, reading a button and reading a potentiometer are the usual first steps with any
board; no tutorial's code or wording was read or used. The pictures are drawn by funground from the Uno's published
measurements (68.6 by 53.4 mm, pins 2.54 mm apart, the order of its pins), not traced from a photo or from another
drawing. `line_link.ino` and the listening code in `board.py` come from the maintainer's own hardware notes, where
they ran on an Uno R3 on 1 December 2026.
