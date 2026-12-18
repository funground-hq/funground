# Project 12: Print and cut a box

A laser cutter is a machine that cuts flat sheets of wood, card or acrylic with a beam of light. It follows lines in
a file, so if you can draw the lines, you can make a real thing. Here you make a box whose sides have teeth, called
**fingers**, that slot into each other, and funground's box library does the work. You say how big the box is and what it is made of. You draw holes and pictures on its faces. The library makes
the fingers, lays the faces out on a sheet and saves the files a laser cutter needs. Then this page takes you from the
file to a real box: a paper print first, then the laser cutter, then putting it together.

![A plywood sheet with five faces of a box and a sun engraved on the front, and an acrylic sheet with the lid](images/12_sun_box.png)

## Get the files

The box library is part of funground. A sketch asks for it by name, next to funground itself:

```py
import funground as f
from funground import box
```

To play first, run the slider box in the gallery, `python examples/gallery/projects/10_finger_box.py`: drag the
sliders and the faces follow.

![Six box faces with fingers on their edges, on a plywood-coloured sheet](../../gallery/images/projects-10_finger_box.png)

Three boxes to start from:

- [`first_box.py`](../../../examples/make/box/first_box.py): a closed box with your name on the front.
- [`sun_box.py`](../../../examples/make/box/sun_box.py): a clear lid on two hinges, slots in the lid, a sun on the front.
- [`pencil_box.py`](../../../examples/make/box/pencil_box.py): a lid held by an elastic cord.

And one to cut before any of them: [`kerf_test.py`](../../../examples/make/box/kerf_test.py), seven tabs and seven
notches that find your laser's kerf (see [Send it to a laser cutter](#send-it-to-a-laser-cutter)).

Run `first_box.py`. It shows the sheet, saves `first_box.pdf`, `first_box.svg`, `first_box.dxf` and
`first_box_assembly.pdf`, and prints a parts list.

## The faces have letters

Every box has six faces. They are named as the six views of a technical drawing, the way engineers name them:

| Letter | Face | You see it |
|---|---|---|
| A | front | from the front, upright |
| B | top | from above, with the front at the bottom |
| C | left | from the left, upright (the front is on its right) |
| D | right | from the right, upright (the front is on its left) |
| E | bottom | from below, with the front at the top |
| F | back | from behind, upright |

Each face is drawn as you see it **from outside the box**. Its corner (0, 0) is the top left, x goes right and y goes
down, in millimetres. Two letters name a **side** of a face: `"BA"` is the top face's front side, where the top
meets the front.

## setup(): say what the box is

```py
def setup():
    f.size(756, 535)
    box.size(100, 80, 60)                            # width, depth, height in mm, outside
    box.material("plywood", thickness=3, kerf=0.2)
    f.no_loop()
```

- **Size.** Width is left to right, depth is front to back, height is bottom to top. These are outside sizes. Add
  `inside=True` if you know the inside size you need, for example to fit a board.
- **Thickness.** Measure your sheet. A "3 mm" sheet is often 2.8 or 3.2 mm, and the fingers must be exactly that long.
- **Kerf.** The laser burns away a thin line, the **kerf**, about 0.1 to 0.3 mm wide. Ask the shop for theirs. The
  library makes every outline bigger by half the kerf, so the parts come out the size you drew.
- **`f.no_loop()`** makes `draw()` run once, so the files are saved once.

Every side starts with **fingers**. Change what you need:

```py
box.leave_out("B")                   # no top: a tray
box.join("BA BC BD BF", "butt")      # the top sits on the walls, glued flat; the first face covers the other's edge
box.loose("B", "on")                 # the top is a loose lid that sits on the walls
box.loose("B", "in")                 # ... or drops in between them, 0.2 mm clear all round
box.loose("B", "on", material="acrylic", thickness=3, kerf=0.15)   # a lid of another material, on its own sheet
box.sheet("A4", material="acrylic")  # that material's sheet size (the start is A3)
```

**Hinges** join a loose lid to a wall:

```py
box.hinge("BF", length=25, leaf=10, bolt="M2")             # two bought hinges at the top's back side
box.hinge("BF", kind="thread", hole=2, pitch=10, inset=6)  # a row of holes for an elastic cord
```

A bought hinge has two leaves that turn on a pin. Measure yours: `length` is how long it is along the side and `leaf`
is how far a leaf reaches from the pin. The library cuts two bolt holes in each leaf's place, and the parts list says
which bolts and nuts to buy. A **thread hinge** needs only cord: lace an elastic cord through the two rows of holes,
round the corner. Pull it tight and the lid stays shut; let it out and it opens like a hinge.

## draw(): mark the faces

```py
def draw():
    face_A()
    box.show()                                       # the sheet on the screen
    box.save("first_box")                            # the files, at real size


def face_A():                                        # A is the front
    face = box.face("A")
    face.cut()
    face.circle(50, 20, 8)                           # cut out: an 8 mm hole
    face.engrave()
    face.text_size(10)                               # letters 10 mm tall
    face.text("My box", 50, 40)                      # engraved
```

`box.face("A")` gives you the front to draw on. It uses funground's own commands (`circle`, `rect`, `text`,
`translate`, `rotate`, `push` and `pop`), in millimetres from the face's top-left corner.

A face has three **modes**. Each says what happens to what you draw next, until you choose another:

| Mode | A closed shape (circle, rect, ...) | A line | On the sheet |
|---|---|---|---|
| `face.cut()` | is cut out: a hole, a slot, or, where it crosses a free edge, a notch | is cut along | red |
| `face.add()` | becomes part of the face, so it is cut round, not out: a tab or a handle | not allowed: a line has no inside | red, as part of the outline |
| `face.engrave()` | is burnt into the surface, filled | is burnt in | blue |

A face starts in cut mode, but write `face.cut()` anyway: whoever reads the sketch then sees what each shape does
without having to remember. Text follows the mode too: cut, each letter is cut out; engraved, it is burnt in.

- **Add only past a free edge.** A tab can stick out past an edge no other face joins, such as a lid's front. Past an
  edge where another face's fingers join, it would be in the way, so the library stops and says which edge.
- **Turning works.** `face.translate()` and `face.rotate()` move the paper, as in [project 11](11_moving_the_paper.md),
  for cuts and engraving alike. `sun_box.py` cuts twelve slots in a ring by turning 30 degrees each time.

The library stops with a plain message if a hole comes too close to an edge where another face joins (it would cut
into the fingers), if an added shape reaches out past such an edge, or if the faces do not fit on the sheet.

## What you get

`box.save("first_box")` writes three files at the sheet's real size, and a picture to put the box together by:

| File | For |
|---|---|
| `first_box.pdf` | printing on paper, and most laser shops |
| `first_box.dxf` | laser and drawing programs such as CorelDraw, LightBurn and Inkscape; in millimetres, with a RED layer to cut and a BLUE layer to engrave |
| `first_box.svg` | the web and Inkscape; check its size when you open it, because some programs read an SVG at 3/4 size |
| `first_box_assembly.pdf` | you, not the cutter: the faces laid out flat round the front, as the box unfolds, so you see which edges meet |

Red lines are cut. Blue is engraved. There is no background, because a cutter treats everything in the file as
something to do. **The faces are labelled, so you know which goes where.** A face with no engraving of your own gets
its letter engraved small in the middle, and "to C" by the side that meets face C. Put those letters on the inside
when you put the box together. A face that you engrave yourself, with a name or a picture, gets no letters: your
picture shows which face it is, and it faces out. A box of two materials saves one set of files for each, such as
`sun_box_plywood.pdf` and `sun_box_acrylic.pdf`. The parts list in the window says each face's size and joints, and
the hinges, bolts and nuts to buy.

## Print it on paper first

Before anything is cut, print the PDF:

1. **Print at actual size**, "100 %", not "fit to page". Fit to page shrinks everything a little.
2. **Measure one face with a ruler.** A face that should be 100 mm wide must measure 100 mm. If it does not, the printer
   scaled it: print again.
3. **Hold the real parts against it.** Push a knob or a button through its hole in the paper, lay a hinge on its holes.
   Paper is cheap; a wrong hole in wood is not.
4. **Make a paper or card model.** Cut the faces out, fold them up and tape them. You will see at once if a hole is on
   the wrong face or upside down.

## Send it to a laser cutter

A beginner sends the file to someone who knows the machine: a school, a library, a makerspace or a laser shop. Ask an
adult to help.

Tell them:

- **The material and its thickness**, for example "3 mm plywood", "3 mm MDF" or "3 mm cast acrylic". Never cut PVC or
  vinyl: burning them gives off a poisonous gas.
- **Red is cut, blue is engraved.** In the DXF these are the layers RED and BLUE.
- **Cut on the lines, with no offset of your own.** The library has already allowed for the kerf. Some programs, such
  as RDWorks or LightBurn, can move the lines out or in; that must be off.
- **The sheet size**, A3 or A4.
- **The lines are 1 point thin.** Some machines cut only "hairline" lines. The shop can set the red lines to hairline
  in its program.

The DXF is in millimetres, and says so. Opened in Inkscape, a 100 mm line measures 100 mm
([how it was checked](../../qa/True_Size_In_Programs.md)).

**Why don't the edges match?** If someone lines up two faces on the screen, edge to edge, the way the fingers will
meet, each finger is a little wider than the gap it goes into: with `kerf=0.2`, about 0.4 mm. That is meant to be
there. The laser burns half a kerf off each side of every line, so the finger shrinks and the gap grows, and they meet.
But only if the kerf is right: with too big a number, nothing fits.

**Cut the kerf test first.** Run [`kerf_test.py`](../../../examples/make/box/kerf_test.py), set `THICKNESS` to your
sheet, and send its file before the box. It is seven small tabs and a strip of seven notches, each pair drawn for one
kerf from 0 to 0.3 mm, with the number engraved. Push each tab into the notch with its number, at right angles. The
one that goes in by hand and holds is your kerf: write it in `box.material()`. If every tab is loose, try the test
again with bigger numbers in `KERFS`. Then cut the whole box.

## Put it together

1. **Lay it out.** Open `first_box_assembly.pdf` and lay the faces out as it shows, the engraved letters up. Each
   "to C" side goes to face C.
2. **Dry fit.** Fold the faces up, letters inside, and push them together without glue. Each face's fingers go into
   the gaps of the next.
3. **Glue.** For wood and MDF, use wood glue (white PVA). Put a thin line in the gaps, push the faces together and hold
   them with tape or rubber bands until it dries. Wipe off what squeezes out.
4. **Hinges.** Put each bolt through the hinge's leaf and the face, from outside, and tighten a nut on the inside.
5. **Thread hinge.** Lace the cord through the first hole in the lid, down through the first hole in the back wall,
   back up round the outside to the next hole in the lid, and so on. Tie a knot at each end.

## No laser cutter?

Print the PDF at actual size onto thick card, about 2 mm, and set the thickness to match. Cut along the red lines with
a craft knife and a metal ruler, on a cutting mat, with an adult. Draw the blue parts with a pen.

## A box with a cord hinge

![A pencil box: five faces with fingers, a finger notch in the front, a row of small holes along the top of the back, and the lid with a row of holes, a tab sticking out of its front edge and the word Pencils](images/12_pencil_box.png)

`pencil_box.py` is 200 by 60 by 40 mm. It uses all three modes:

- **Cut:** the front has a half-circle notch in its top edge, for your finger. The circle is drawn half off the face,
  so it cuts a notch.
- **Add:** the lid has a tab, 40 mm wide, that sticks out 12 mm past its front edge, over the notch. Your finger goes
  into the notch and lifts the tab. The rectangle starts 8 mm inside the lid, so it joins the lid in one piece.
- **Engrave:** the name on the lid.

The lid sits on the walls, and a row of holes along its back side and the top of the back wall holds the elastic
cord.

```py
def face_B():                                        # the lid
    face = box.face("B")
    face.add()                                       # the tab joins the lid's outline
    face.rect(face.width / 2 - 20, face.height - 8, 40, 20, 6)
    face.engrave()
    face.text(NAME, face.width / 2, face.height / 2)
```

## Look inside: fingers by hand

The library builds each face from funground's own paths, and you can do the same. Two faces meet along a side. Cut
the side into an odd number of pieces. One face gets pieces 0, 2, 4 and so on; the other gets pieces 1, 3, 5. Each
finger is as deep as the sheet is thick, so it fills the gap in the other face.

Here are two panels that meet along one edge, 70 mm long, cut into seven pieces of 10 mm. The sheet is 3 mm thick.
`f.mm(1)` is how many funground units make one millimetre (about 2.83), so `.scale(f.mm(1))` makes a path drawn in
millimetres its real size. Each panel is a rectangle joined to its fingers with `|` (union), which makes one outline.

```python
import funground as f

T = 3          # how thick the sheet is, in mm
PIECES = 7     # the shared edge is cut into 7 pieces
SIZE = 10      # each piece is 10 mm long, so the edge is 70 mm

f.size(f.mm(100), f.mm(110))
first = f.path().rect(0, 0, 70, 40 - T)        # each panel without the strip along the shared edge
second = f.path().rect(0, T, 70, 40 - T)
for k in range(PIECES):
    if k % 2 == 0:
        first = first | f.path().rect(k * SIZE, 40 - T, SIZE, T)     # a finger on the first panel
    else:
        second = second | f.path().rect(k * SIZE, 0, SIZE, T)        # a finger on the second panel

f.no_fill()
f.stroke("red")
f.draw_path(first.translate(10, 10).scale(f.mm(1)))
f.draw_path(second.translate(10, 60).scale(f.mm(1)))
f.save("two_panels.pdf")
f.show()
```

Look at the two edges. Where one has a finger, the other has a gap. Stand them up at a right angle in your head: the
fingers of the bottom of the first fill the gaps in the top of the second.

The library also allows for the kerf. By hand, you make an outline bigger by half of it:

```py
def cut(shape):
    return shape | shape.expand_stroke(KERF, join="miter")
```

`expand_stroke(KERF)` is the shape a line `KERF` wide would paint along the outline: half of it outside, half inside.
`|` adds it on, so the outline grows by half the kerf all round. `join="miter"` keeps the corners square.

## Challenge cards

- **Your own box.** Measure something you want to keep, such as a set of cards or a small board, and make a box that
  fits it with `inside=True`.
- **A window.** Cut a big rectangle out of the lid and glue a piece of clear acrylic under it.
- **A board box.** Make holes in the front for knobs and buttons, and a port in the left side for the USB cable. Hold
  the real parts against the paper print first.
- **Patterns.** Engrave a rangoli from [project 2](02_rangoli.md) on the lid. Turn and repeat, as `sun_box.py` does.

**This is new, and under testing.** The library makes exactly the same tray and lid as the hand-written script it
replaces, line for line. We had a box cut with it: it was too tight, and none of the sides went in. The fingers were
right; the kerf was too big for that laser, and nobody had cut a test. So cut the kerf test first. If something does
not fit, measure it, change the numbers, and print on paper again.
