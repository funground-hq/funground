"""Learning environments on funground-physics: agents that act in a physics world, for reward.

    from funground_physics.learn import Balance, cross_entropy, evaluate, Player

    env = Balance()
    agent = cross_entropy(env, generations=10)       # a few seconds: watch it learn to balance
    print(evaluate(env, agent))                      # 500.0: it never drops the pole

Environments have the shape of Gymnasium's (reset, step, observation_space, action_space) without needing it;
`env.as_gymnasium()` gives a real gymnasium.Env for libraries such as Stable-Baselines3.
"""
from __future__ import annotations

from ._env import Environment
from ._envs import ENVIRONMENTS, Balance, Crawler, Drone, Reach3D, Reacher, make
from ._learners import (LinearPolicy, QTable, cross_entropy, evaluate, hill_climb, q_learning, random_search,
                        run_episode)
from ._play import Player, keyboard_action, play
from ._spaces import Box, Discrete

__all__ = ["Environment", "Box", "Discrete", "Balance", "Drone", "Reacher", "Crawler", "Reach3D", "make", "ENVIRONMENTS",
           "LinearPolicy", "QTable", "random_search", "hill_climb", "cross_entropy", "q_learning", "evaluate",
           "run_episode", "Player", "play", "keyboard_action"]
