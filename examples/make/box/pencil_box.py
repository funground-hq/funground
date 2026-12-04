"""A pencil box whose lid is held by an elastic cord: a thread hinge.

A row of small holes runs along the lid's back side and the top of the back wall. Lace an elastic cord through them,
round the corner: pull it tight and the lid stays shut; let it out and the lid opens like a hinge. The lid has a tab
that sticks out over the front, and the front has a notch under the tab, so a finger can lift the lid. The lid has
your name.

A face has three modes, and each part below says which one it uses before it draws:
- face.cut(): a closed shape is cut out of the face (a hole, or a notch where it crosses an edge); a line is cut along.
- face.add(): a closed shape becomes part of the face, so it is cut round, not out: the tab.
- face.engrave(): what follows is burnt into the surface: the name.
Guide: docs/guide/projects/14_print_a_box.md.
"""
import funground as f
from funground import box

NAME = "Pencils"


def setup():
    f.size(756, 535)
    box.size(200, 60, 40)
    box.material("MDF", thickness=3, kerf=0.2)
    box.loose("B", "on")                             # the lid sits on the walls
    box.hinge("BF", kind="thread", hole=2, pitch=10, inset=6)
    f.no_loop()


def draw():
    face_A()
    face_B()
    box.show()
    box.save("pencil_box")


def face_A():                                        # the front: a notch in its top side, for a finger
    face = box.face("A")
    face.cut()
    face.circle(face.width / 2, 0, 20)               # half of it is off the face, so it cuts a notch


def face_B():                                        # the lid: a tab to lift it, and the name
    face = box.face("B")
    face.add()                                       # the tab joins the lid's outline
    face.rect(face.width / 2 - 20, face.height - 8, 40, 20, 6)   # 12 mm out past the front edge, over the notch
    face.engrave()
    face.text_align("center", "center")
    face.text_size(12)
    face.text(NAME, face.width / 2, face.height / 2)


f.run()
