"""My first box: a closed box with fingers on every side and a name engraved on the front.

Keep box.py in the same folder. Run this sketch and it shows the sheet, then saves first_box.pdf, first_box.svg and
first_box.dxf at their real size for a laser cutter, and prints the parts list. Red lines are cut; blue is engraved.
Guide: docs/guide/projects/14_print_a_box.md.
"""
import funground as f
import box

NAME = "My box"


def setup():
    f.size(756, 535)
    box.size(100, 80, 60)                            # width, depth, height in mm, outside
    box.material("plywood", thickness=3, kerf=0.2)   # measure the sheet; ask the shop for the kerf
    f.no_loop()


def draw():
    face_A()
    box.show()
    box.save("first_box")


def face_A():                                        # A is the front
    face = box.face("A")
    face.engrave()
    face.text_align("center", "center")
    face.text_size(10)                               # letters 10 mm tall
    face.text(NAME, face.width / 2, face.height / 2)


f.run()
