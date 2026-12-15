# 13 · Balance a pole yourself: what an "environment" is.
#
# Reinforcement learning (RL) is learning by trying: an *agent* acts in an *environment*, and gets a *reward*
# (a number: more is better) that says how well it is doing. Here the environment is a cart with a pole hinged
# on top. Every 1/30 s the agent:
#   1. gets an *observation*: four numbers - where the cart is, how fast it moves, how far the pole leans,
#      how fast the pole is falling
#   2. chooses an *action*: push left, do nothing, or push right
#   3. gets a reward of 1 for every step the pole stays up
# An *episode* ends when the pole falls or the cart leaves the track, or after 500 steps (a perfect score).
# Before letting a computer learn it, try it: left and right arrows push the cart. It is harder than it looks.

import funground as f
from funground_physics.learn import Balance, Player

player = Player(Balance(), policy=None, seed=1)          # policy=None: you are the agent, on the keyboard


def setup():
    f.size(600, 400)


def draw():
    player.draw()                                        # steps the environment, draws it and its numbers


f.run()
