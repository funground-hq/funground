"""Small learners in plain Python: enough to watch a machine learn, in a computer or in the browser.

They are deliberately simple, so a learner can read them:

  * LinearPolicy: each action is a weighted sum of what the agent sees. Few numbers, so they can be found by
    trying: for Balance, 15 numbers are enough.
  * random_search, hill_climb and cross_entropy look for good weights by running episodes and keeping what
    scores best. No gradients, no neural networks: "evolution" in miniature.
  * QTable and q_learning learn from every step instead, for small discrete problems: the classic
    reinforcement-learning algorithm, in about thirty lines.

For bigger problems, use as_gymnasium() and a real library (Stable-Baselines3, CleanRL); nothing here is needed.
"""
from __future__ import annotations

import json
import math
import random
from collections.abc import Callable, Sequence

from ._spaces import Box, Discrete


class LinearPolicy:
    """Actions as weighted sums of the observation (and a constant). Discrete: the action with the largest sum.
    Continuous: each sum squashed into its action's range."""

    def __init__(self, observation_size: int, action_space: Box | Discrete, weights: Sequence[float] | None = None):
        self.observation_size = observation_size
        self.action_space = action_space
        self.outputs = action_space.n if isinstance(action_space, Discrete) else action_space.size
        self.size = self.outputs * (observation_size + 1)
        self.weights = list(weights) if weights is not None else [0.0] * self.size
        if len(self.weights) != self.size:
            raise ValueError(f"this policy needs {self.size} weights, not {len(self.weights)}")

    @classmethod
    def for_env(cls, env, weights: Sequence[float] | None = None) -> "LinearPolicy":
        return cls(env.observation_space.size, env.action_space, weights)

    def sums(self, observation: Sequence[float]) -> list[float]:
        n = self.observation_size + 1
        out = []
        for k in range(self.outputs):
            w = self.weights[k * n:(k + 1) * n]
            out.append(w[-1] + sum(wi * oi for wi, oi in zip(w, observation)))
        return out

    def __call__(self, observation: Sequence[float]):
        sums = self.sums(observation)
        if isinstance(self.action_space, Discrete):
            return max(range(self.outputs), key=lambda k: sums[k])
        actions = []
        for s, lo, hi in zip(sums, self.action_space.low, self.action_space.high):
            actions.append(lo + (math.tanh(s) + 1) / 2 * (hi - lo))
        return actions

    def save(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"observation_size": self.observation_size, "weights": self.weights}, fh)

    @classmethod
    def load(cls, path: str, env) -> "LinearPolicy":
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return cls(data["observation_size"], env.action_space, data["weights"])


def run_episode(env, policy: Callable, seed: int | None = None, max_steps: int | None = None) -> float:
    """Play one episode with `policy` (observation -> action) and return its total reward."""
    obs, _ = env.reset(seed=seed)
    total = 0.0
    steps = 0
    while True:
        obs, reward, terminated, truncated, _ = env.step(policy(obs))
        total += reward
        steps += 1
        if terminated or truncated or (max_steps is not None and steps >= max_steps):
            return total


def evaluate(env, policy: Callable, episodes: int = 5, seed: int = 0) -> float:
    """The mean total reward over `episodes` episodes, with seeds seed, seed + 1, ...: the same test every time."""
    return sum(run_episode(env, policy, seed + i) for i in range(episodes)) / episodes


Progress = Callable[[int, float, LinearPolicy], None]


def random_search(env, tries: int = 100, episodes: int = 3, spread: float = 1.0, seed: int = 0,
                  progress: Progress | None = None) -> LinearPolicy:
    """Try random weights and keep the best: a baseline, and surprisingly good at Balance."""
    rng = random.Random(seed)
    best, best_score = LinearPolicy.for_env(env), -math.inf
    for i in range(tries):
        candidate = LinearPolicy.for_env(env, [rng.gauss(0, spread) for _ in range(best.size)])
        score = evaluate(env, candidate, episodes, seed=1000)
        if score > best_score:
            best, best_score = candidate, score
        if progress:
            progress(i, best_score, best)
    return best


def hill_climb(env, rounds: int = 100, episodes: int = 3, step: float = 0.5, seed: int = 0,
               progress: Progress | None = None) -> LinearPolicy:
    """Nudge the weights at random; keep a nudge only if it scores better. Halve the nudges when stuck."""
    rng = random.Random(seed)
    best = LinearPolicy.for_env(env)
    best_score = evaluate(env, best, episodes, seed=1000)
    stuck = 0
    for i in range(rounds):
        candidate = LinearPolicy.for_env(env, [w + rng.gauss(0, step) for w in best.weights])
        score = evaluate(env, candidate, episodes, seed=1000)
        if score > best_score:
            best, best_score, stuck = candidate, score, 0
        else:
            stuck += 1
            if stuck >= 10:
                step, stuck = step / 2, 0
        if progress:
            progress(i, best_score, best)
    return best


def cross_entropy(env, generations: int = 20, population: int = 30, elite: int = 6, episodes: int = 2,
                  spread: float = 1.0, seed: int = 0, progress: Progress | None = None) -> LinearPolicy:
    """The cross-entropy method: sample a population of weights around a mean, keep the best few (the elite),
    move the mean to their average and the spread to theirs, and repeat."""
    rng = random.Random(seed)
    size = LinearPolicy.for_env(env).size
    mean = [0.0] * size
    sd = [spread] * size
    best, best_score = LinearPolicy.for_env(env), -math.inf
    for g in range(generations):
        scored = []
        for _ in range(population):
            weights = [rng.gauss(m, s) for m, s in zip(mean, sd)]
            policy = LinearPolicy.for_env(env, weights)
            scored.append((evaluate(env, policy, episodes, seed=1000 + g * 7), weights))
        scored.sort(key=lambda item: item[0], reverse=True)
        top = [w for _, w in scored[:elite]]
        mean = [sum(col) / elite for col in zip(*top)]
        extra = spread * 0.5 * max(0.0, 1 - g / max(1, generations - 1))   # extra noise early on, none at the end,
        sd = [math.sqrt(sum((x - m) ** 2 for x in col) / elite) + extra + 0.02   # so the search does not settle too soon
              for col, m in zip(zip(*top), mean)]
        if scored[0][0] > best_score:
            best_score, best = scored[0][0], LinearPolicy.for_env(env, scored[0][1])
        if progress:
            progress(g, best_score, best)
    return best


class QTable:
    """For a discrete action space: a table of how good each action is in each (rounded) situation.

    Observations are numbers, so each is cut into `bins` pieces between -limit and limit; the pieces together
    name a situation. The table starts empty (all zeros) and fills as the agent plays.
    """

    def __init__(self, actions: int, bins: int = 8, limit: float = 1.0) -> None:
        self.actions = actions
        self.bins = bins
        self.limit = limit
        self.table: dict[tuple, list[float]] = {}

    def situation(self, observation: Sequence[float]) -> tuple:
        out = []
        for v in observation:
            t = (min(max(v, -self.limit), self.limit) + self.limit) / (2 * self.limit)
            out.append(min(int(t * self.bins), self.bins - 1))
        return tuple(out)

    def values(self, observation: Sequence[float]) -> list[float]:
        return self.table.setdefault(self.situation(observation), [0.0] * self.actions)

    def __call__(self, observation: Sequence[float]) -> int:
        values = self.values(observation)
        return max(range(self.actions), key=lambda a: values[a])


def q_learning(env, episodes: int = 300, bins: int = 8, learning_rate: float = 0.2, discount: float = 0.99,
               explore: float = 0.2, seed: int = 0, progress: Callable[[int, float, QTable], None] | None = None
               ) -> QTable:
    """Learn a QTable by playing: after each step, move the value of what was done towards
    reward + discount * (the best value of where it led). Explore a random action `explore` of the time,
    less as it learns."""
    if not isinstance(env.action_space, Discrete):
        raise ValueError("q_learning needs an environment with a discrete action space")
    rng = random.Random(seed)
    q = QTable(env.action_space.n, bins)
    for episode in range(episodes):
        obs, _ = env.reset(seed=seed + episode)
        total = 0.0
        chance = explore * (1 - episode / episodes)
        while True:
            values = q.values(obs)
            action = rng.randrange(q.actions) if rng.random() < chance else max(range(q.actions), key=values.__getitem__)
            next_obs, reward, terminated, truncated, _ = env.step(action)
            total += reward
            best_next = 0.0 if terminated else max(q.values(next_obs))
            values[action] += learning_rate * (reward + discount * best_next - values[action])
            obs = next_obs
            if terminated or truncated:
                break
        if progress:
            progress(episode, total, q)
    return q
