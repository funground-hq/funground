# DD-001: Smooth drawing between physics steps

| | |
|---|---|
| Stories | FP-23 |
| Status | Accepted |
| ADRs | [ADR-0021](../adr/0021-draw-a-blend-of-the-last-two-steps.md) |

## Problem

Physics moves in fixed steps of 1/60 s (ADR-0003). A screen refreshes at its own rate: 60, 90, 120 or 144 Hz,
or unevenly when the browser is busy. On a 90 Hz screen some frames take one step and some none, so a body
that moves steadily is *drawn* jerkily: still, jump, jump, still…

```
 physics steps    |      |      |      |      |      |        every 16.7 ms
 frames (90 Hz)   |    |    |    |    |    |    |    |        every 11.1 ms
 drawn without    ●    ●    ●──● ●    ●──●  ●   ●──●          moved 0 or 1 step per frame: judder
 drawn blended    ●  ●  ●  ●  ●  ●  ●  ●  ●                   moved the same small amount each frame
```

## Goals and non-goals

- **Goals:** steady motion on any refresh rate, in 2D and 3D; no change at all to the physics; on by default.
- **Non-goals:** predicting ahead (extrapolation); blending joint drawings (they are thin lines, and the
  error is under one step).

## Options

| Option | For | Against |
|---|---|---|
| A. Draw the newest state (today) | simple, no lag | judders whenever frame and step rates differ |
| B. **Blend the last two states** by how far the clock is into the next step | smooth, exact for steady motion, physics untouched | drawn up to one step (16.7 ms) behind |
| C. Extrapolate from the newest state by velocity | no lag | overshoots at every bounce and collision, so bodies poke into walls |
| D. Variable time step | always matches the frame | breaks determinism (ADR-0017) and stability |

**Chosen: B.** This is the standard method from "Fix Your Timestep!" (Glenn Fiedler). One step of lag is too
small to notice; walls poking through (C) and losing determinism (D) are not.

## Design

```
 update(dt):  waiting += dt
              while waiting ≥ step:   remember poses ("previous") → step → waiting −= step
              alpha = waiting / step                      (0 ≤ alpha < 1: how far into the next step)
 draw:        pose drawn = previous + (current − previous) × alpha
```

- **The blend factor.** `alpha` is set at the end of `update()`. A hand `step()` sets it to 1 (draw the
  newest state), so stepping frame by frame, `reset()` and the learning `Player` show exact states.
- **2D.** Before each step, `_step()` records `(x, y, angle)` for every moving body in Box2D units.
  `_draw2d` asks `world._drawn_pose(body)`, which blends position linearly and angle along the shorter way
  round. `body.x`, `body.y` and `body.angle` still give the true, newest state: only drawing blends.
- **3D.** Before each step, `_step()` copies MuJoCo's geom positions and rotation matrices (two numpy
  arrays). `frame()` blends positions linearly and matrices linearly, then makes the matrix columns unit
  length again. At ≤ 12° per step the difference from true rotation blending is invisible.
- **Teleports.** Moving a body by code (`move_to`, setting `x`/`y`/`angle`, `reset`, `restore`, or a 3D
  rebuild when bodies are added) clears the previous state, so nothing is drawn sliding across the screen.
- **Switch.** `world.smooth = False` draws the newest state, as before.

## Testing

- `state_hash` is the same after the same steps with `smooth` on and off.
- Frames of 1/90 s over a steadily moving body: the drawn x advances by the same amount each frame (±10 %);
  with `smooth = False` it does not.
- `move_to` then draw: the drawn pose is the new pose, at once.
- 3D: the same steady-motion check on `frame()` instance positions.

## Risks and open questions

- Code that draws its own extras at `body.x` (labels, effects) sees the newest pose: up to one step ahead of
  the body's drawing. `world.drawn_position(body)` gives the blended pose for such drawings.

## In short

Draw each body between its last two physics states, by how far the clock is into the next step. Motion is
smooth on any screen, physics is untouched, and drawing lags by at most one step.
