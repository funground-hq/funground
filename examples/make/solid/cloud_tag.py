"""From a 2D shape to a file for the printer, in five steps: a cloud-shaped key tag.

1. Draw a shape. 2. Lift it into a solid. 3. Check it. 4. Lay it flat. 5. Save it for the slicer.
It saves cloud_tag.3mf (open it in your slicer) and cloud_tag.png (the shape, and the tag it made).
Guide: docs/solid/shape_to_print/30_minutes.md. Change THICK or HOLE and run it again.
"""
import funground as f
from funground import solid

THICK = 4              # mm: how tall the shape is lifted
HOLE = 6               # mm across: the hole for a key ring

# 1. Draw a shape. Its numbers are millimetres: three circles and a rounded bar make a cloud, and a hole is cut out.
cloud = (f.path().circle(20, 30, 28)
         .union(f.path().circle(38, 22, 34))
         .union(f.path().circle(56, 30, 26))
         .union(f.path().rect(14, 28, 50, 16, 8))
         .difference(f.path().circle(14, 32, HOLE)))

# 2. Lift it into a solid, THICK mm tall. Then stand it up, as a sign would stand.
tag = solid.extrude(cloud, THICK)
standing = tag.rotate(x=90)
print("size:", [round(n, 1) for n in standing.size], "mm, printable:", standing.is_printable())

# 3. Check it, as a printer would see it.
print(solid.check(standing))

# 4. The check says the cloud's round underside would need supports, and that .lay_flat() turns it. So turn it.
flat = standing.lay_flat()
print(solid.check(flat))

# 5. Save it for the slicer: a .3mf says its size in millimetres, and keeps a name and a colour.
flat.save("cloud_tag.3mf", color="skyblue", name="cloud tag")
print("saved cloud_tag.3mf:", [round(n, 1) for n in flat.size], "mm")

f.size(800, 400)
f.background("white")
f.push()
f.translate(40, 60)
f.scale(4)                                    # the drawing, 4 pixels to the millimetre
f.fill("skyblue")
f.no_stroke()
f.draw_path(cloud)
f.pop()
f.image(solid.render(flat, 400, 400, tilt=45, color="skyblue"), 400, 0)
f.save("cloud_tag.png")
f.show()
