# 16 · Q-learning: learning the value of each action, situation by situation.
#
# CEM (example 15) judges whole episodes. Q-learning learns from every single step. It keeps a table:
# for each *situation* (the observation, rounded into a few bins - "pole leaning a bit right, falling fast")
# and each action, a guess of the total future reward, called its *Q-value*. After each step it nudges the
# guess for what it just did towards:
#       the reward it got  +  0.99 x the best Q-value of the situation it landed in
# (0.99 is the *discount*: reward soon counts a little more than reward later). It acts by picking the
# action with the highest Q-value, but sometimes acts at random to *explore* - to find out what else works.
# This trains 600 episodes (a few seconds), then shows the result and how the score grew.

import funground as f
from funground_physics.learn import Balance, Player, evaluate, q_learning

env = Balance()
scores = []
table = q_learning(env, episodes=600, bins=6, progress=lambda episode, total, q: scores.append(total))
print("situations seen:", len(table.table))
print("on 5 new episodes:", evaluate(env, table, episodes=5, seed=1000))
player = Player(env, table, seed=1000)


def setup():
    f.size(600, 400)


def draw():
    player.draw()
    # The score of every training episode, averaged in groups of 20, as a line.
    left, bottom, width, height = 380, 130, 200, 80
    f.no_stroke()
    f.fill(255, 255, 255, 210)
    f.rect(left - 10, bottom - height - 26, width + 20, height + 36)
    f.fill("black")
    f.text_size(11)
    f.text("training score (out of 500)", left, bottom - height - 12)
    groups = [sum(scores[i:i + 20]) / 20 for i in range(0, len(scores), 20)]
    f.stroke("seagreen")
    f.stroke_width(2)
    for i in range(1, len(groups)):
        f.line(left + (i - 1) * width / len(groups), bottom - height * groups[i - 1] / 500,
               left + i * width / len(groups), bottom - height * groups[i] / 500)


f.run()
