# Move with the arrow keys
import funground as f

x = 320


def setup():
    f.size(640, 400)


def draw():
    global x
    if f.key_down("left"):
        x = x - 4
    if f.key_down("right"):
        x = x + 4
    f.background("navy")
    f.circle(x, 200, 50)


f.run()
