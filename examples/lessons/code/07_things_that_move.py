# A ball that moves
import funground as f


def setup():
    f.size(640, 400)


def draw():
    f.background("navy")
    f.fill("gold")
    x = f.frame_count * 3
    f.circle(x, 200, 60)


f.run()
