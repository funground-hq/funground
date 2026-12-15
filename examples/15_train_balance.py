# 15 · Let the computer learn: the cross-entropy method.
#
# The agent's policy is linear: each action gets a score, a weighted sum of the observation's numbers plus a
# constant; it takes the action with the highest score. Learning means finding good weights. The cross-entropy
# method (CEM) does it like breeding:
#   1. invent a population of 30 policies: random weights, spread around a guess (at first, all zeros)
#   2. let each play two episodes and total its reward
#   3. keep the best 6 (the "elite"); move the guess to their average, and the spread to how much they differ
#   4. repeat - the spread shrinks as the elite agree, and the guess homes in on weights that work
# This takes a few seconds, before the window opens; the chart shows the best score in each generation.
# The learned weights are saved to balance_policy.json; LinearPolicy.load() brings them back.

import funground as f
from funground_physics.learn import Balance, LinearPolicy, Player, cross_entropy, evaluate

env = Balance()
history = []


def progress(generation, best, mean_policy):
    history.append(best)
    print(f"generation {generation + 1}: best {best:.0f}")


policy = cross_entropy(env, generations=12, population=30, elite=6, progress=progress)
print("on 5 new episodes:", evaluate(env, policy, episodes=5, seed=1000))
policy.save("balance_policy.json")
player = Player(env, policy, seed=1000)


def setup():
    f.size(600, 400)


def draw():
    player.draw()
    # The learning curve: one bar per generation, 500 (a perfect episode) at full height.
    left, bottom, height = 420, 120, 80
    f.no_stroke()
    f.fill(255, 255, 255, 200)
    f.rect(left - 10, bottom - height - 24, 180, height + 34)
    f.fill("black")
    f.text_size(11)
    f.text("best score per generation", left, bottom - height - 10)
    for i, best in enumerate(history):
        f.fill("seagreen")
        h = height * max(0, best) / 500
        f.rect(left + i * 13, bottom - h, 10, h)


f.run()
