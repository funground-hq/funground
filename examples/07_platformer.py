# 07 · A platformer: a game built on physics.
#
# Games usually want physics that is *mostly* real. Here:
#   * the player keeps upright (keep_upright) so it never tips over, and has no friction on its sides
#   * it walks by setting its sideways speed directly, but falls and jumps with real gravity
#   * it may jump only while it touches something below its feet
#   * coins are sensors: shapes that notice what enters them but push nothing away (on_sense)
#   * a lift is scripted: it moves where the code says, ignores gravity, and carries what stands on it
#   * crates are ordinary bodies to push around
# Arrows move, up or space jumps. Collect every coin.

import math

import funground as f
from funground_physics import World

world = World(gravity=20)               # games feel snappier with more than Earth's gravity
coins = []
score = 0


def setup():
    global player, lift
    f.size(720, 420)
    world.walls(f.width, f.height)
    for x, y, w in ((180, 320, 160), (420, 250, 140), (620, 170, 140), (250, 150, 120)):
        world.box(x, y, w, 16, fixed=True, friction=0.8)
    lift = world.box(60, 300, 80, 14, scripted=True)
    lift.fill = "darkorange"
    for x in (300, 330):
        crate = world.box(x, 360, 34, 34, friction=0.6)
        crate.fill, crate.stroke = "peru", "saddlebrown"
    for x, y in ((180, 290), (420, 220), (640, 140), (250, 120), (60, 120), (520, 370)):
        coin = world.ball(x, y, 18, fixed=True, sensor=True)
        coin.look = draw_coin           # draw it your own way: called with the body, at (0, 0)
        coins.append(coin)
    player = world.capsule(100, 360, 40, 28, angle=90, friction=0)
    player.keep_upright()
    player.fill = "royalblue"
    world.on_sense = collect


def draw_coin(coin):
    f.fill("gold")
    f.stroke("darkgoldenrod")
    f.stroke_width(2)
    f.ellipse(0, 0, 18 * abs(math.cos(world.time * 3)) + 2, 18)      # it spins (in a cartoon way)


def collect(sensor, visitor):
    global score
    if visitor is player and sensor in coins:
        coins.remove(sensor)
        sensor.remove()                 # never remove bodies *during* a step; on_sense runs after it, so it is safe
        score += 1


def on_feet():
    """Is anything under the player? Cast a short ray down from its middle."""
    for dx in (-10, 0, 10):
        hit = world.ray(player.x + dx, player.y, player.x + dx, player.y + 38)
        if hit is not None and hit.body is not player:
            return True
    return False


def draw():
    f.background("lavender")
    walk = (f.key_down("right") - f.key_down("left")) * 220
    vx, vy = player.velocity
    player.velocity = (walk, vy)        # walking is set directly: no sliding, instant stops
    # The lift goes up and down by itself: a scripted body is moved by setting its velocity.
    lift.velocity = (0, 120 * math.cos(world.time * 1.2))
    world.update()
    world.draw()
    f.fill("black")
    f.text_size(16)
    f.text(f"coins {score}" + ("   all collected!" if not coins else ""), 30, 44)


def key_pressed():
    if f.key in ("up", " ") and on_feet():
        player.push(0, -520)            # a jump is a sudden change of velocity, upwards


f.run()
