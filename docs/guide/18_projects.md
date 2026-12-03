# 18. Projects

You have learned the pieces. Now put them together. A project is a bigger piece of work that uses
many things at once. Each one has its own page, and each comes in three stages.

1. **Make it work.** A small version. It does one thing, and it runs.
2. **Make it yours.** Change it. Add the things you care about.
3. **Make it shine.** The full version in the examples gallery. Read it, run it, and borrow from it.

At the end of each project there are **challenge cards**. Each card is one short job to try on your own.
There is no right answer. If it looks good to you, it is done.

## How to use a project page

1. Read the intro and **How it works**. It shows the core idea, with short pieces from the real example.
2. Copy the Stage 1 code into a file and run it. Every complete example on a project page runs
   as printed. A short piece marked as a fragment is not a whole program. It goes into your own sketch.
3. Pick the Stage 2 ideas you like, one at a time. Run it after each one.
4. Run the full example from the gallery, then read its code. The top of the file explains how it works.
5. Try a challenge card. Pick any one.

You do not have to do the projects in order. Pick the one that sounds like fun.

## The projects

| # | Project | What you make | Main skills | Level |
|---|---|---|---|---|
| 1 | [Event poster series](projects/01_event_posters.md) | A poster designer: flip through events, type a headline, save layered PDF and SVG files, then make an A3 print-ready PDF (a fourth stage) | layers, text, gradients, booleans, saving, `fit_text_size`, bleed and marks | Beginner+ |
| 2 | [Rangoli and mandala generator](projects/02_rangoli.md) | A symmetric festival pattern with sliders, saved as SVG for printing | transforms, booleans, `color_mode("hsb")`, controls | Beginner+ |
| 3 | [Raga explorer](projects/03_raga_explorer.md) | Hear a raga over a drone, watch each swara light up, then sing it back | `raga`, `melody`, `drone`, microphone | Beginner+ |
| 4 | [Voice-controlled game](projects/04_voice_game.md) | A bird that flies through gates as you use your voice | microphone, collisions, sound effects | Beginner+ |
| 5 | [Typographic portrait](projects/05_typographic_portrait.md) | A photo redrawn from letters whose size follows brightness; a vector PDF for large prints | `load_image`, pixels, `text`, PDF | Beginner+ |
| 6 | [Kinetic type](projects/06_kinetic_type.md) | A word made of dots that scatter at the mouse and come back; saved as a GIF | `text_to_points`, `Vector`, `noise`, `save_gif` | Beginner+ |
| 7 | [Scratch card](projects/07_scratch_card.md) | Prizes under a foil layer that you scratch off with the mouse, with sounds | `layer`, `erase`, `pluck`, `tone`, mouse | Beginner |
| 8 | [Flow-field print](projects/08_flow_field_print.md) | Thousands of noise-guided lines, saved as a vector PDF for a big print | `noise`, `Vector`, `layer`, blend, PDF | Beginner+ |
| 9 | [Generative posters](projects/09_generative_posters.md) | An A3 poster series from a grid of glowing shapes and a fitted headline, with the design ideas behind it: format, grid, variation, palette, hierarchy, space, type | `size("A3", margin=)`, `mm`, `grid`, `color_mode("hsb")`, `blend_mode`, `fit_text_size`, `new_page`, PDF | Beginner+ |
| 10 | [From pixels to marks](projects/10_pixels_to_marks.md) | A photo, then your camera, redrawn as squares, dots, letters, lines and words, in six steps that open in Play | `get`, `map_range`, `camera`, `lerp_color`, `save_gif` | Beginner |
| 11 | [Moving the paper](projects/11_moving_the_paper.md) | A flower, built in eight steps that open in Play, to see what `translate`, `rotate`, `push` and `pop` do to the paper you draw on; with exercises and answers | `translate`, `rotate`, `push`, `pop`, `saved_state`, `ellipse_mode`, `reset_matrix` | Beginner |
| 12 | [A cardboard puppet that copies you (servos)](projects/12_servo_puppet.md) | A camera measures your shoulder angles and an ESP32 turns two servos. Desktop only, not yet run on real hardware | `ml.pose`, `Vector`, `camera`, pyserial (your own install) | Advanced |
| 13 | [A box from a laser cutter](projects/13_finger_box.md) | Six panels with fingers that lock together, sized with sliders, your name engraved, saved as a true-size PDF for a laser cutter (or card and a craft knife) | `mm`, path booleans, `expand_stroke`, `text_path`, PDF | Beginner+ |
| 14 | [Print and cut a box](projects/14_print_a_box.md) | A box from its size and material with the box library: holes, engraving, lids and hinges drawn on lettered faces, then printed on paper, cut by a laser shop and put together | `from funground import box`, `translate`, `rotate`, PDF, DXF | Beginner+ |

**Previous:** [17. Ragas and talas](17_ragas_and_talas.md)

**Next:** [19. Studios: the same picture, twice](19_studios.md)
