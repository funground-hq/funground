# 19 · Learning in 3D: an arm that reaches.
#
# The same Environment shape works for a 3D world. Reach3D is a three-joint arm (base, shoulder, elbow) that
# must touch a red ball with its tip; the reward each step is minus the distance, in metres. Its observation
# describes the target the way the arm "feels" it: how far to turn, how much further to reach, how much
# higher to climb. This compares three agents, one after another, on the same targets:
#   random      - acts at random
#   by hand     - a three-line controller: turn towards it, lift towards its height, stretch towards it
#   learned     - a linear policy trained by CEM (half a minute before the window opens)
# A linear policy only gets part of the way here (each joint's best move depends on the others' angles), so
# the hand controller wins: a good reason to try a neural-network learner (example 18).
# Drag the mouse to look round.

import funground as f
from funground_physics.learn import Player, Reach3D, cross_entropy, evaluate


def by_hand(o):
    clip = lambda v: max(-1.0, min(1.0, v))
    turn, reach, climb = o[6], o[7], o[8]
    return [clip(4 * turn), clip(-3 * climb), clip(3 * reach)]


env = Reach3D()
env.max_steps = 100                                       # shorter episodes train faster
learned = cross_entropy(env, generations=15, population=24, elite=5, episodes=2,
                        progress=lambda g, best, p: print(f"generation {g + 1}: best {best:.1f}"))
env.max_steps = 200
agents = [("random", "random"), ("by hand", by_hand), ("learned", learned)]
for name, agent in agents:
    if agent != "random":
        print(f"{name:8s} average reward {evaluate(env, agent, episodes=4, seed=300):7.1f}")
which = 0
player = Player(env, agents[0][1], seed=300)


def setup():
    f.size(env.width, env.height)


def draw():
    global which, player
    env.world.look_with_mouse()
    player.draw()
    f.fill("black")
    f.text_size(16)
    f.text(f"agent: {agents[which][0]}", 16, env.height - 20)
    if player.episode > 0:                                # after each episode, the next agent
        which = (which + 1) % len(agents)
        player = Player(env, agents[which][1], seed=300)


f.run()
