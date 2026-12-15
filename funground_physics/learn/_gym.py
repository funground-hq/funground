"""Wrapping an Environment as a gymnasium.Env, for libraries that expect one (Stable-Baselines3, CleanRL...).

Imported only by Environment.as_gymnasium(), so neither gymnasium nor numpy is needed otherwise.
"""
from __future__ import annotations

import gymnasium
import numpy as np

from ._spaces import Box, Discrete


def _space(space):
    if isinstance(space, Discrete):
        return gymnasium.spaces.Discrete(space.n)
    return gymnasium.spaces.Box(np.array(space.low, dtype=np.float32), np.array(space.high, dtype=np.float32),
                                dtype=np.float32)


def wrap(env):
    class Wrapped(gymnasium.Env):
        metadata = {"render_modes": []}

        def __init__(self) -> None:
            self.inner = env
            self.observation_space = _space(env.observation_space)
            self.action_space = _space(env.action_space)

        def reset(self, *, seed=None, options=None):
            super().reset(seed=seed)
            obs, info = env.reset(seed=seed, options=options)
            return np.array(obs, dtype=np.float32), info

        def step(self, action):
            if isinstance(env.action_space, Box):
                action = [float(a) for a in np.asarray(action).reshape(-1)]
            else:
                action = int(action)
            obs, reward, terminated, truncated, info = env.step(action)
            return np.array(obs, dtype=np.float32), reward, terminated, truncated, info

        def close(self):
            env.close()

    Wrapped.__name__ = f"{type(env).__name__}Gym"
    return Wrapped()
