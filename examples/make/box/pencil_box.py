"""A pencil box whose lid is held by an elastic cord: a thread hinge.

A row of small holes runs along the lid's back side and the top of the back wall. Lace an elastic cord through them,
round the corner: pull it tight and the lid stays shut; let it out and the lid opens like a hinge. The front has a
finger notch to lift the lid, and the lid has your name. Keep box.py in the same folder.
Guide: docs/guide/projects/14_print_a_box.md.
"""
import funground as f
import box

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
    face.circle(face.width / 2, 0, 20)               # half of it is off the face, so it cuts a notch


def face_B():                                        # the lid: the name, engraved
    face = box.face("B")
    face.engrave()
    face.text_align("center", "center")
    face.text_size(12)
    face.text(NAME, face.width / 2, face.height / 2)


f.run()
