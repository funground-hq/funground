# 09 · Slingshot: aiming with physics you can predict.
#
# Pull the stone back with the mouse and let go. Its speed is set from how far you pulled, and then only gravity
# acts on it, so its path is a parabola you can draw in advance: x = x0 + vx t, y = y0 + vy t + g t^2 / 2.
# The dotted line is that sum, worked out before the throw; watch the real stone follow it.
# Knock both green targets off their tower. r builds the towers again.

import funground as f
from funground_physics import World

world = World(gravity=9.8)
SLING = (120, 300)                     # where the stone sits before a pull
POWER = 7                              # pixels a second of speed for each pixel pulled
targets = []
pulling = False


def setup():
    f.size(860, 440)
    build()


def build():
    world.clear()
    targets.clear()
    world.walls(f.width, f.height, top=False)
    world.box(SLING[0], 370, 14, 120, fixed=True)                   # the sling's post
    for left in (520, 700):
        for row in range(4):                                         # a tower of planks and posts
            y = 412 - row * 62
            world.box(left, y, 12, 50, density=0.6).fill = "burlywood"
            world.box(left + 70, y, 12, 50, density=0.6).fill = "burlywood"
            world.box(left + 35, y - 31, 96, 12, density=0.6).fill = "peru"
        target = world.ball(left + 35, 412 - 4 * 62 + 18, 30)
        target.fill = "limegreen"
        target.data = target.y                                       # remember where it started
        targets.append(target)


def pull():
    """Where the stone is while pulled: towards the mouse, but at most 100 px from the sling."""
    dx, dy = f.mouse_x - SLING[0], f.mouse_y - SLING[1]
    far = max(1, (dx * dx + dy * dy) ** 0.5)
    k = min(1, 100 / far)
    return SLING[0] + dx * k, SLING[1] + dy * k


def draw():
    global pulling
    f.background("aliceblue")
    world.update()
    world.draw(joints=False)

    if f.is_mouse_pressed and not pulling:
        pulling = True
    x, y = pull() if pulling else SLING
    vx, vy = (SLING[0] - x) * POWER, (SLING[1] - y) * POWER
    if pulling:
        # The prediction: the same sum the engine will do, in big steps of 1/20 s.
        g = world.gravity[1] * world.scale                           # gravity in pixels a second squared
        f.fill("slategray")
        f.no_stroke()
        for i in range(1, 30):
            t = i / 20
            f.circle(x + vx * t, y + vy * t + g * t * t / 2, 4)
        f.stroke("saddlebrown")
        f.stroke_width(4)
        f.line(SLING[0] - 8, SLING[1], x, y)
        f.line(SLING[0] + 8, SLING[1], x, y)
        if not f.is_mouse_pressed:                                   # let go: throw!
            pulling = False
            stone = world.ball(x, y, 26, density=4, bullet=True)
            stone.fill = "dimgray"
            stone.velocity = (vx, vy)
    f.no_stroke()
    f.fill("dimgray")
    f.circle(x, y, 26)

    down = sum(1 for t in targets if t.removed or t.y > t.data + 40)
    f.fill("black")
    f.text_size(15)
    f.text(f"targets down: {down} of {len(targets)}" + ("  - well done!" if down == len(targets) else ""), 24, 34)


def key_pressed():
    if f.key == "r":
        build()


f.run()
