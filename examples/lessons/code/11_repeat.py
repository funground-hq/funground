# A row of circles
import funground as f

f.size(640, 400)
f.background("white")
f.fill("gold")
for i in range(8):
    f.circle(60 + i * 75, 200, 50)
f.show()
