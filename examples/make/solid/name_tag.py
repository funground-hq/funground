"""A name tag to 3D print: raised letters on a rounded plate, with a hole for a key ring.

Run it: it saves name_tag.3mf (open it in your slicer) and shows the tag. Move the mouse left and right to turn it;
press R for a finished picture, which it also saves as name_tag.png. Change NAME to yours.
Guide: docs/solid/learners.md.
"""
import funground as f
from funground import solid

NAME = "Asha"

f.text_size(12)                                     # the font's em: capitals about 8.7 mm tall
f.text_style("bold")
f.text_align("center", "center")
letters = solid.extrude(f.text_path(NAME, 0, 0), 2).translate(0, 0, 3)     # 2 mm tall, standing on the plate

plate = (solid.box(50, 22, 3).translate(-25, -11, 0)    # a 3 mm plate ...
         + solid.cylinder(3, 22).translate(-25, 0, 0)    # ... with round ends
         + solid.cylinder(3, 22).translate(25, 0, 0))
hole = solid.cylinder(5, 6).translate(-28, 0, -1)       # taller than the plate, so it cuts right through
tag = plate - hole + letters

tag.save("name_tag.3mf")
print("Saved name_tag.3mf:", tag.size, "mm,", round(tag.volume), "mm3 of plastic")

picture = None


def setup():
    f.size(600, 400)


def draw():
    f.background("white")
    if picture is not None:
        f.image(picture, 0, 0)
        return
    f.fill("darkorange")
    solid.draw(tag, f.width / 2, f.height / 2, 420, turn=f.mouse_x - 300, tilt=35)
    f.fill("grey")
    f.text_size(14)
    f.text("move the mouse to turn it, R for a picture", f.width / 2, f.height - 20)


def key_pressed():
    global picture
    if f.key in ("r", "R"):
        picture = solid.render(tag, f.width, f.height, turn=f.mouse_x - 300, tilt=35, color="darkorange")
        picture.save("name_tag.png")
    else:
        picture = None


f.run()
