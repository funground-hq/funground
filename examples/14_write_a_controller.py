# 14 · Write a controller: a policy by hand.
#
# A *policy* is the agent's rule for choosing: a function from observation to action. Before any learning,
# write one yourself. A good human rule for the pole: "move the cart under the pole" - if it leans right
# (angle above 0) or is falling right (spin above 0), push right. Weighting the numbers and adding them up is
# a *linear policy*:  score = 1.0 * angle + 0.5 * spin   ->  push right if score > 0, else left.
# Run it and watch the score. Then change the weights: what happens with 0.0 * spin? with -1.0 * angle?
# In example 15 the computer finds weights like these by itself.

import funground as f
from funground_physics.learn import Balance, Player, evaluate

ANGLE_WEIGHT = 1.0
SPIN_WEIGHT = 0.5


def my_policy(observation):
    position, speed, angle, spin = observation
    score = ANGLE_WEIGHT * angle + SPIN_WEIGHT * spin
    return 2 if score > 0 else 0          # actions: 0 left, 1 nothing, 2 right


env = Balance()
print("average over 5 episodes:", evaluate(env, my_policy, episodes=5))      # quick check, without drawing
player = Player(env, my_policy, seed=1)


def setup():
    f.size(600, 400)


def draw():
    player.draw()


f.run()
