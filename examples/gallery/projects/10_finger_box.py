"""Finger-jointed box

Six flat faces that fit together into a box, drawn at their real size for a laser cutter. Each side has teeth
(fingers) that slot into the gaps of the face it meets, so the box holds together with a dab of glue or none. Use the
sliders to set the box's width, depth and height and the thickness of your sheet, in millimetres. "save" writes
box.pdf, box.svg and box.dxf: open the PDF in the laser cutter's program. Red lines are cut; blue is engraved.
Guide: docs/guide/projects/12_print_a_box.md.

How it works:
- funground's box library does the work: `from funground import box`. box.size() and box.material() say what the box
  is, and the library works out the six faces, cuts the fingers and lays the faces out on an A3 sheet.
- The faces have letters, as the views of a technical drawing do: A front, B top, C left, D right, E bottom, F back.
- draw() tells the library the sliders' values on every frame, so the sheet follows them as you drag.
- box.face("A") is the front. You draw on it in millimetres from its top-left corner, in one of three modes:
  face.cut() cuts a closed shape out (a hole) or cuts along a line, face.add() makes a closed shape part of the face
  (a tab out past a free edge), and face.engrave() burns it into the surface: that is how the name gets on the front.
- box.show() fits the sheet into the window. box.save() draws it again at its real size, without the plywood colour
  and the brown letters, because a cutter would treat a filled rectangle as one more shape to engrave.
- A laser burns away a thin line, about KERF wide, so a piece comes out a little smaller than its line. The library
  makes every outline bigger by half of that. Guide project 12 shows how fingers and the kerf work, by hand.

Make it yours:
- Put your own name in NAME, or make it bigger with face.text_size().
- Measure your sheet with a ruler or callipers and set the thickness slider to it: the fingers must be as long as the
  sheet is thick, or they stick out or fall short.
- Ask what kerf your laser cutter burns, and change KERF. If the joints are loose, make it bigger; if they will not go
  together, make it smaller. Cut one corner first to test it.
- Cut a hole in the top: in draw(), face = box.face("B"), then face.cut() and face.circle(50, 40, 15) is a hole
  30 mm across.
- Set LID to False for an open tray.
"""
import funground as f
from funground import box

NAME = "My box"         # engraved on the front
KERF = 0.2              # how wide a line the laser burns away, in mm
LID = True              # False leaves the top out

width = depth = height = thickness = save_button = None


def setup():
    global width, depth, height, thickness, save_button
    f.size(756, 535)                                 # an A3 sheet, 1.8 pixels for each mm
    width = f.create_slider(40, 130, 100, step=1, label="width mm")
    depth = f.create_slider(40, 120, 80, step=1, label="depth mm")
    height = f.create_slider(30, 120, 60, step=1, label="height mm")
    thickness = f.create_slider(2, 6, 3, step=0.5, label="sheet mm")
    save_button = f.create_button("save")
    if not LID:
        box.leave_out("B")                           # B is the top


def draw():
    box.size(width.value(), depth.value(), height.value())             # in mm, outside
    box.material("plywood", thickness=thickness.value(), kerf=KERF)
    face_A()
    box.show()
    if save_button.clicked():
        box.save("box")


def face_A():                                        # A is the front
    face = box.face("A")
    face.engrave()
    face.text_align("center", "center")
    face.text_size(10)                               # letters 10 mm tall
    face.text(NAME, face.width / 2, face.height / 2)


f.run()
