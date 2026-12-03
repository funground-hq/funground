"""A sun box: a plywood box with a clear acrylic lid that sits on the walls and opens on two bought hinges.

Twelve slots are cut round the lid's middle by turning, and a sun is engraved on the front. The lid is cut from
acrylic, so it goes on a sheet of its own: the sketch saves sun_box_plywood and sun_box_acrylic, each as PDF, SVG
and DXF. The parts list says which hinges, bolts and nuts to buy. Keep box.py in the same folder.
Guide: docs/guide/projects/14_print_a_box.md.
"""
import funground as f
import box


def setup():
    f.size(840, 300)
    box.size(120, 120, 70)
    box.material("plywood", thickness=3, kerf=0.2)
    box.loose("B", "on", material="acrylic", thickness=3, kerf=0.15)   # B is the top: a lid, on its own sheet
    box.hinge("BF", length=25, leaf=10, bolt="M2")                     # at the top's back side (F is the back)
    f.no_loop()


def draw():
    face_A()
    face_B()
    box.show()
    box.save("sun_box")


def face_A():                                        # the front: a sun, engraved
    face = box.face("A")
    face.engrave()
    face.translate(face.width / 2, face.height / 2)
    face.circle(0, 0, 24)
    for _ in range(16):
        face.triangle(15, -3, 15, 3, 24, 0)
        face.rotate(360 / 16)


def face_B():                                        # the lid: twelve slots round the middle, cut out
    face = box.face("B")
    face.translate(face.width / 2, face.height / 2)
    for _ in range(12):
        face.rect(30, -2, 18, 4, 2)
        face.rotate(30)


f.run()
