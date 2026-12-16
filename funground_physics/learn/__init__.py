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
from ._spaces import Box, Discrete



def __getattr__(name):
    # The player opens a FunGround window, so it is imported only when asked for: training needs no FunGround
    # (ADR-0024).
    if name in ("Player", "play", "keyboard_action"):
        from . import _play
        return getattr(_play, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = ["Environment", "Box", "Discrete", "Balance", "Drone", "Reacher", "Crawler", "Reach3D", "make", "ENVIRONMENTS",
           "LinearPolicy", "QTable", "random_search", "hill_climb", "cross_entropy", "q_learning", "evaluate",
           "run_episode", "Player", "play", "keyboard_action"]
