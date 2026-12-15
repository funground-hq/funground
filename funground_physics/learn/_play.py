"""Watching and playing an environment in a funground sketch.

`Player` runs an environment inside an ordinary sketch: call `player.draw()` in draw(). The action comes from a
policy (a trained agent), from the keyboard (you are the agent: the environment is a game), or from nothing
(random actions). It shows the step, the reward and the total, and starts a new episode when one ends.

    import funground as f
    from funground_physics.learn import Balance, Player

    player = Player(Balance())                  # keys: left and right arrows

    def setup():
        f.size(600, 400)

    def draw():
        player.draw()

    f.run()

`play(env, policy)` does the same in one line, for the command line: python -m funground_physics.learn balance
"""
from __future__ import annotations

from collections.abc import Callable

import funground as f

from ._spaces import Discrete


def keyboard_action(env):
    """The action the arrow keys and space ask for, for each built-in environment (None: no key is down)."""
    left, right = f.key_down("left"), f.key_down("right")
    up, down, space = f.key_down("up"), f.key_down("down"), f.key_down("space")
    name = env.name
    if name == "balance":
        push = (1 if right else 0) - (1 if left else 0)
        return [float(push)] if getattr(env, "continuous", False) else push + 1
    if name == "drone":
        lift = 1.0 if (up or space) else 0.0
        l, r = lift, lift
        if left:
            l, r = max(l - 0.5, 0.0), min(r + 0.6, 1.0) if lift else 0.6
        if right:
            l, r = min(l + 0.6, 1.0) if lift else 0.6, max(r - 0.5, 0.0)
        if getattr(env, "continuous", True):
            return [l, r]
        return [0, 1, 2, 3][(1 if l > 0.5 else 0) + (2 if r > 0.5 else 0)]
    if name == "reach3d":
        a, d = (1.0 if f.key_down("a") else 0.0), (1.0 if f.key_down("d") else 0.0)
        return [(1.0 if right else 0.0) - (1.0 if left else 0.0), (1.0 if up else 0.0) - (1.0 if down else 0.0), d - a]
    if name in ("reacher", "crawler"):
        return [(1.0 if right else 0.0) - (1.0 if left else 0.0), (1.0 if up else 0.0) - (1.0 if down else 0.0)]
    space_ = env.action_space
    return space_.n // 2 if isinstance(space_, Discrete) else [0.0] * space_.size


class Player:
    """Runs `env` one agent step at a time, at its real speed, inside a funground sketch.

    policy: observation -> action. None means you play with the keyboard; "random" takes random actions.
    """

    def __init__(self, env, policy: Callable | str | None = None, seed: int | None = None,
                 background="ivory", show_numbers: bool = True, pause_between: float = 1.0) -> None:
        self.env = env
        self.policy = policy
        self.background = background
        self.show_numbers = show_numbers
        self.pause_between = pause_between
        self.episode = 0
        self.results: list[float] = []
        self._seed = seed
        self._waiting = 0.0
        self._ended_at: float | None = None
        self._clock = 0.0
        self.observation, _ = env.reset(seed=seed)
        self.terminated = self.truncated = False

    def choose(self):
        if self.policy is None:
            return keyboard_action(self.env)
        if self.policy == "random":
            return self.env.action_space.sample(self.env.random)
        return self.policy(self.observation)

    def advance(self, seconds: float) -> None:
        """Take as many agent steps as `seconds` of simulated time hold."""
        env = self.env
        self._clock += seconds
        if self._ended_at is not None:
            if self._clock - self._ended_at >= self.pause_between:
                self.episode += 1
                self.observation, _ = env.reset(seed=None if self._seed is None else self._seed + self.episode)
                self.terminated = self.truncated = False
                self._ended_at = None
            return
        step_time = env.frame_skip * env.world.step_size
        self._waiting = min(self._waiting + seconds, 4 * step_time)
        while self._waiting >= step_time - 1e-9 and self._ended_at is None:
            self._waiting -= step_time
            self.observation, _, self.terminated, self.truncated, _ = env.step(self.choose())
            if self.terminated or self.truncated:
                self.results.append(env.total_reward)
                self._ended_at = self._clock

    def draw(self, seconds: float | None = None) -> None:
        """Advance by this frame's time (f.delta_time unless given) and draw everything."""
        self.advance(f.delta_time if seconds is None else seconds)
        env = self.env
        f.background(self.background)
        f.push()
        dx, dy = self.camera()
        f.translate(dx, dy)
        env.draw()
        f.pop()
        if self.show_numbers:
            self._numbers()

    def camera(self) -> tuple[float, float]:
        """Follows a body that leaves the canvas (the crawler) by sliding the view along."""
        follow = getattr(self.env, "body", None) if self.env.name == "crawler" else None
        if follow is None:
            return 0.0, 0.0
        return min(0.0, f.width / 3 - follow.x), 0.0

    def _numbers(self) -> None:
        env = self.env
        f.no_stroke()
        f.fill(0, 0, 0, 170)
        f.text_size(13)
        who = "you (arrow keys)" if self.policy is None else "random" if self.policy == "random" else "agent"
        lines = [f"{env.name}   played by {who}",
                 f"episode {self.episode + 1}   step {env.steps}   reward {env.last_reward:+.2f}   total {env.total_reward:.1f}"]
        if self.results:
            lines.append(f"last {self.results[-1]:.1f}   best {max(self.results):.1f}")
        for i, line in enumerate(lines):
            f.text(line, 12, 10 + i * 17)
        if self._ended_at is not None:
            f.text_size(22)
            f.fill(0, 0, 0, 200)
            f.text("crashed" if self.terminated and env.name == "drone" else "episode over", 12, 70)


def play(env, policy: Callable | str | None = None, seed: int | None = None, max_frames: int | None = None) -> Player:
    """Open a window and run `env` with `policy` (None: the keyboard; "random"), until the window closes.

    This builds the sketch itself, so call it instead of writing setup() and draw(), never inside them.
    """
    from funground.api import canvas_sketch          # funground's internal: run a sketch from given functions

    player = Player(env, policy, seed)

    def setup():
        f.size(env.width if env.name != "crawler" else 600, env.height)

    def draw():
        player.draw()

    canvas_sketch().run_namespace({"setup": setup, "draw": draw}, max_frames=max_frames)
    return player
