# Three snowmen
import funground as f


def snowman(x, y):
    f.fill("white")
    f.circle(x, y, 80)
    f.circle(x, y - 65, 50)
    f.fill("black")
    f.rect(x - 20, y - 115, 40, 28)


f.size(640, 400)
f.background("skyblue")
snowman(120, 300)
snowman(320, 300)
snowman(520, 300)
f.show()
