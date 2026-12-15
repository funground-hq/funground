# 4. Making games

<p><img src="../images/07_platformer.png" width="45%"> <img src="../images/08_pinball.gif" width="20%">
<img src="../images/09_slingshot.png" width="32%"></p>

Examples: `07_platformer.py`, `08_pinball.py`, `09_slingshot.py`.

A game wants physics that is *mostly* real: real falling and real collisions, but a player who never tips
over and stops the moment you let go of the key. This chapter is the toolbox for that.

## Three kinds of body

| Kind | Made with | Moves by | Pushed by others? | Use for |
|---|---|---|---|---|
| ordinary | (the default) | forces, collisions, gravity | yes | balls, crates, the player |
| *fixed* | `fixed=True` | never | no | floors, walls, platforms |
| *scripted* | `scripted=True` | only the velocity your code sets | no | lifts, moving platforms, doors |

A scripted lift: `lift.velocity = (0, 120 * math.cos(world.time))` each frame. Whatever stands on it rides
along, because the engine knows how the lift moves.

## A player who feels right

```python
player = world.capsule(100, 360, 40, 28, angle=90, friction=0)
player.keep_upright()                         # never turns over
...
walk = (f.key_down("right") - f.key_down("left")) * 220
player.velocity = (walk, player.velocity[1])  # sideways: set directly, so it stops at once
if jump_pressed and on_feet():
    player.push(0, -520)                      # upwards: a real jump, then real gravity
```

No friction stops it sticking to walls. `on_feet()` asks the world whether something is just below:

## Rays: looking along a line

`world.ray(x1, y1, x2, y2)` returns the first body the line from (x1, y1) to (x2, y2) meets, as a *hit*
(`hit.body`, `hit.x`, `hit.y`, `hit.normal` - the direction straight out of the surface - and
`hit.distance`), or `None`. Uses: is anything under my feet, can the guard see the player, where does the
laser hit. `all=True` returns every body along the line.

## Events: when things touch

```python
world.on_touch = touched          # touched(a, b) runs as two bodies begin to touch
world.on_sense = collect          # collect(sensor, visitor) runs as a body enters a sensor
```

These run after each step, so you may remove bodies inside them. Or ask instead of being told:
`world.touches()` (pairs that began touching this frame), `body.touching` (what it touches now),
`body.touches(other)`.

A *sensor* (`sensor=True`) is a shape that notices what enters it but pushes nothing away: coins, finish
lines, trigger zones. It is drawn dashed, unless you give the body a `look`.

## Drawing bodies your own way

`body.look = my_draw` replaces a body's plain shapes: `my_draw(body)` is called already moved and turned to
the body, so draw it around (0, 0). Also `body.fill`, `body.stroke`, `body.visible`, and `body.data`, which
holds anything you like (a score, a health bar, the frame it was hit).

## Layers: what collides with what

```python
ghost = world.ball(..., layer="ghosts")
world.ignore("ghosts", "walls")        # ghosts pass through walls
world.ignore("bullets")                # bullets pass through each other
world.collide("ghosts", "walls")       # undo
```

## Ground through points, and loops

`world.ground(points)` makes fixed land through many points: hills, a track. It is solid seen from above.
With `loop=True` the points close into a shape that keeps bodies inside it (`inside=False`: outside it).
The pinball table is one loop.

## Fast things: bullets

A small fast body can pass right through a thin one between two steps. `bullet=True` makes the engine check
its whole path every step - for pinballs, projectiles, anything fast and small.

## Saving and restoring a moment

`snap = world.snapshot()` remembers where everything is and how it moves; `world.restore(snap)` puts it
back - an undo, a replay, a "try again from here". `world.reset()` puts every body back where it started.
The same scene stepped the same way always gives the same result (`world.state_hash()` lets you check),
which makes replays and fair competitions possible.

## Things to try

1. Platformer: add a scripted platform moving sideways, and a coin you can only reach from it.
2. Pinball: add a sensor lane at the top that doubles the score while the ball is in it.
3. Slingshot: use `world.ray` to draw where the stone would first hit, instead of the dotted curve.

**In short:** fixed, ordinary and scripted bodies; a player that keeps upright and sets its own sideways
speed; rays to look, events and sensors to react, layers to choose collisions, bullets for speed, and
snapshots to rewind.
