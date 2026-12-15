"""The environment: a physics world that an agent acts in, step by step, for reward.

It has the shape of a Gymnasium environment (`reset(seed)` gives (observation, info); `step(action)` gives
(observation, reward, terminated, truncated, info)), so anything written for Gymnasium can drive it, and
`as_gymnasium()` wraps it as one. It does not need Gymnasium, numpy or any learning library: the physics knows
nothing about rewards, and the learning knows nothing about Box2D.

    world  ◄── build()      the scene, made afresh on every reset (so a seed gives exactly the same episode)
      │    ◄── act(action)   the agent's choice becomes motor speeds, thrusts, pushes
      │        world.step()  `frame_skip` fixed steps
      └──►    observe()     what the agent sees: a list of numbers
              reward()      how well it is doing this step
              done()        whether the episode is over (fell, crashed, reached)

A subclass fills in build, act, observe, reward and done (and may draw extra things in `draw_extras`).
"""
from __future__ import annotations

import random
from typing import Any

from .._world2d import World
from ._spaces import Box, Discrete


class Environment:
    """Base class for a learning environment on a 2D world. Subclass it; see the module's docstring."""

    name = "environment"
    observation_space: Box
    action_space: Box | Discrete
    max_steps = 1000            # an episode is cut short ("truncated") after this many agent steps
    frame_skip = 2              # physics steps per agent step: the agent decides 30 times a second
    width, height = 600, 400    # the canvas it is drawn on, in pixels
    gravity: float | tuple[float, float] = 9.8
    scale = 50

    def __init__(self) -> None:
        self.world: World | None = None
        self.random = random.Random()
        self.steps = 0
        self.total_reward = 0.0
        self.last_action: Any = None
        self.last_reward = 0.0
        self._seed: int | None = None

    # ---- to fill in
    def make_world(self):
        """A fresh world for each episode: 2D by default; a 3D environment returns a three.World."""
        return World(gravity=self.gravity, scale=self.scale)

    def build(self, world) -> None:
        """Make the scene in a fresh world. Use self.random for anything random."""
        raise NotImplementedError

    def act(self, action) -> None:
        """Turn the agent's action into forces, motor speeds or pushes."""
        raise NotImplementedError

    def observe(self) -> list[float]:
        raise NotImplementedError

    def reward(self) -> float:
        raise NotImplementedError

    def done(self) -> bool:
        """True when the episode is over before max_steps (the agent fell, crashed or got there)."""
        return False

    def info(self) -> dict:
        return {}

    def draw_extras(self) -> None:
        """Draw anything that is not a body (a target, a score), after the world, with funground."""

    # ---- the Gymnasium-shaped interface
    def reset(self, seed: int | None = None, options: dict | None = None) -> tuple[list[float], dict]:
        if seed is not None:
            self._seed = seed
            self.random.seed(seed)
        elif self._seed is None:
            self.random.seed()
        if self.world is not None:
            self.world.close()           # free the last episode's world now: Box2D allows 128 at once
        self.world = self.make_world()
        self.build(self.world)
        self.steps = 0
        self.total_reward = 0.0
        self.last_action, self.last_reward = None, 0.0
        return self.observe(), self.info()

    def step(self, action) -> tuple[list[float], float, bool, bool, dict]:
        if self.world is None:
            raise RuntimeError("call reset() before step()")
        if isinstance(self.action_space, Box):
            action = self.action_space.clip(action if isinstance(action, (list, tuple)) else list(action))
        elif not self.action_space.contains(int(action)):
            raise ValueError(f"action {action!r} is not one of 0 to {self.action_space.n - 1}")
        else:
            action = int(action)
        for _ in range(self.frame_skip):
            self.act(action)
            self.world.step()
            for body in self.world._bodies:
                body._clear_pending()
        self.steps += 1
        reward = float(self.reward())
        terminated = bool(self.done())
        truncated = not terminated and self.steps >= self.max_steps
        self.total_reward += reward
        self.last_action, self.last_reward = action, reward
        return self.observe(), reward, terminated, truncated, self.info()

    def close(self) -> None:
        self.world = None

    def draw(self) -> None:
        """Draw the world and the extras with funground (for play() and recordings)."""
        if self.world is not None:
            self.world.draw()
            self.draw_extras()

    def as_gymnasium(self):
        """This environment as a gymnasium.Env (needs gymnasium and numpy installed)."""
        from ._gym import wrap
        return wrap(self)

    # ---- helpers for subclasses
    @property
    def seconds(self) -> float:
        """Simulated seconds since the episode began."""
        return self.world.time if self.world is not None else 0.0
