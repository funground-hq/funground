# Learning physics with FunGround

A guide in six chapters, from a single falling ball to agents that teach themselves. Each chapter comes with
examples you can run, change and break. Every new word is explained where it first appears, and collected
in the [glossary](glossary.md).

| Chapter | You will make | Examples |
|---|---|---|
| [1. A first world](01_first_world.md) | a ball that falls and bounces | 01 |
| [2. Materials and forces](02_materials_and_forces.md) | bouncy, slippery, heavy things; pushes and engines | 02, 03 |
| [3. Joints](03_joints.md) | pendulums, a bridge, a car | 04, 05, 06 |
| [4. Making games](04_making_games.md) | a platformer, pinball, a slingshot | 07, 08, 09 |
| [5. Three dimensions](05_three_d.md) | falling solids, printed parts, a robot arm | 10, 11, 12 |
| [6. Learning agents](06_learning.md) | agents that learn to balance, land and reach | 13 – 19 |

<p>
<img src="../images/04_pendulums.png" width="32%"> <img src="../images/08_pinball.png" width="15%">
<img src="../images/11_printed_parts.png" width="24%"> <img src="../images/15_train_balance.png" width="24%">
</p>

## Setting up

```bash
pip install funground-physics            # 2D physics (Box2D)
pip install "funground-physics[three]"   # + 3D physics (MuJoCo) and the 3D renderer
pip install "funground-physics[learn]"   # + Gymnasium, for bigger learning libraries
```

Run an example: `python examples/01_falling_ball.py`. A window opens; close it to stop.

## How a physics sketch works

Every example has the same shape: a FunGround sketch (`setup()` once, `draw()` every frame) with a *world*
inside it. You make bodies in the world; each frame you let the world move on, then draw it.

```
 setup()                      draw()  - 60 times a second
 ───────                      ──────────────────────────────────────────────
 world = World(...)    ┌──▶   read keys and mouse, change things
 world.ball(...)       │      world.update()   ← the physics engine works out where everything is now
 world.box(...)        │      world.draw()     ← every body is drawn with ordinary FunGround shapes
                       └───   (anything else you like: scores, labels, effects)
```

You never write the physics yourself: you describe *what is there* and *what pushes it*, and the engine
(Box2D for 2D, MuJoCo for 3D) works out the motion.

**In short:** six chapters, each with examples; install, run an example, then read along and change it.
