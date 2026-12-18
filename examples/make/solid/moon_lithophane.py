"""A lithophane: a thin plate that shows a picture when you hold it up to a window or a lamp.

The picture is drawn here in code (a moon over hills), but any photo works: solid.lithophane("photo.jpg", 80).
The plate is thin where the picture is light, so light glows through there, and thick where it is dark. A frame
keeps it flat and stiff. Print it in white; how much light gets through depends on your filament, so print a small
one first. It saves moon_lithophane.3mf and a picture of the drawing beside the plate.
Guide: docs/solid/designers.md.
"""
import funground as f
from funground import solid

WIDTH = 80             # mm across the picture
FRAME = 4              # mm of frame round it
SEED = 3

f.size(800, 400)
f.noise_seed(SEED)

# the picture: 320 x 200 pixels, drawn as on any canvas
scene = f.create_graphics(320, 200)
scene.no_stroke()
for y in range(200):                                  # a sky that darkens upward
    scene.fill(f.lerp_color("midnightblue", "lightsteelblue", y / 200))
    scene.rect(0, y, 320, 1)
scene.fill("white")
scene.circle(230, 60, 70)                             # the moon
scene.fill("midnightblue")
scene.circle(250, 50, 60)                             # ... a crescent
for layer, shade in enumerate(("dimgray", "black")):  # two rows of hills, the nearer darker
    scene.fill(shade)
    scene.begin_shape()
    scene.vertex(0, 200)
    for x in range(0, 321, 8):
        scene.vertex(x, 120 + 40 * layer + 50 * f.noise(x * 0.01, layer * 5))
    scene.vertex(320, 200)
    scene.end_shape(True)

plate = solid.lithophane(scene, WIDTH)                # 0.8 mm where white, 3 mm where black
w, d, h = plate.size
frame = (solid.box(w + 2 * FRAME, d + 2 * FRAME, 5).translate(-FRAME, -FRAME, 0)
         - solid.box(w - 1, d - 1, 7).translate(0.5, 0.5, -1))       # overlaps the plate's edge by 0.5 mm, so they join
lithophane = plate + frame

lithophane.save("moon_lithophane.3mf")
print("Saved moon_lithophane.3mf:", [round(n, 1) for n in lithophane.size], "mm, printable:",
      lithophane.is_printable())
for line in solid.mesh_resource(plate).approximations:
    print(" -", line)

f.background("white")
f.image(scene, 20, 100, 360, 225)
f.image(solid.render(lithophane, 400, 400, tilt=50, color="ivory"), 400, 0)
f.save("moon_lithophane.png")
f.show()
