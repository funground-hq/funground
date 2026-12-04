"""A kerf test: a strip of notches and seven tabs to cut before a box, to find the kerf to give box.material().

A laser burns away a thin line, the kerf, so every part comes out a little smaller than drawn. The box library
draws each finger half a kerf bigger all round to make up for it. Too big a number and nothing fits; too small and
the joints are loose. Ask the shop to cut this first, on the lines, with no offset of their own.

The top row is seven small tabs, cut apart; the bottom strip has seven notches. Each tab and notch is drawn for one
kerf, engraved under it: 0 mm, 0.05 mm, up to 0.3 mm. Push each tab into the notch with the same number, at right
angles, as two faces of a box meet. The snug one, that goes in by hand and holds, is your kerf: write it in
box.material(). (The tabs are apart so that each is tried on its own: on one strip they would all go in at once.)
Set THICKNESS to your sheet, measured. Saves kerf_test.pdf, kerf_test.svg and kerf_test.dxf, red cut, blue engraved.
Guide: docs/guide/projects/12_print_a_box.md.
"""
import funground as f

THICKNESS = 3                                  # mm: measure your sheet; the tabs and notches are this deep
KERFS = [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3]   # mm: one tab and one notch for each
FINGER = 10                                    # mm, as the box's fingers
CELL, STRIP = 18, 22                           # mm: the room for each pair, and each strip's height
SHEET = (len(KERFS) * CELL + 20, 2 * (STRIP + THICKNESS) + 30)   # mm, with a margin


def setup():
    f.size(round(f.mm(SHEET[0])), round(f.mm(SHEET[1])))
    f.no_loop()


def draw():
    f.background("#ecd9b4")                    # the sheet, on the screen only
    draw_strips(f)
    sheet = f.create_graphics(round(f.mm(SHEET[0])), round(f.mm(SHEET[1])))
    draw_strips(sheet)
    for kind in ("pdf", "svg", "dxf"):
        sheet.save(f"kerf_test.{kind}")
    print("Saved kerf_test as PDF, SVG and DXF: red is cut, blue is engraved. Print it at 100 % first.")


def draw_strips(canvas):
    length = len(KERFS) * CELL
    tabs = f.path()
    notches = f.path().rect(0, 0, length, STRIP)
    for i, kerf in enumerate(KERFS):
        middle = (i + 0.5) * CELL
        tab = FINGER + kerf                    # half a kerf bigger on each side, as the box draws a finger
        notch = FINGER - kerf                  # and the gap it goes into half a kerf smaller on each side
        piece = f.path().rect(i * CELL + 2, THICKNESS, CELL - 4, STRIP)      # each tab its own piece, 4 mm apart
        tabs = tabs | piece | f.path().rect(middle - tab / 2, 0, tab, THICKNESS)
        notches = notches - f.path().rect(middle - notch / 2, 0, notch, THICKNESS)
    for strip, top in ((tabs, 10), (notches, 20 + STRIP + THICKNESS)):
        canvas.no_fill()
        canvas.stroke("red")
        canvas.stroke_width(1)                 # a hairline: 1 point in the files
        canvas.draw_path(strip.translate(10, top).scale(f.mm(1)))
        canvas.no_stroke()
        canvas.fill("blue")
        canvas.text_size(f.mm(3.5))
        canvas.text_align("center", "center")
        for i, kerf in enumerate(KERFS):
            x, y = f.mm(10 + (i + 0.5) * CELL), f.mm(top + THICKNESS + STRIP / 2 + 2)
            canvas.draw_path(canvas.text_path(f"{kerf:g}", x, y))   # letter outlines: the cutter needs no font


f.run()
