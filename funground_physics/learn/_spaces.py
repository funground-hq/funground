"""Action and observation spaces: what an agent may do and what it sees. Small, with no numpy needed.

They mirror Gymnasium's `Box` and `Discrete`, so an environment converts to a Gymnasium one without surprises
(`as_gymnasium()`), but they work on plain Python lists, in Pyodide too.
"""
from __future__ import annotations

import random as _random
from collections.abc import Sequence


class Discrete:
    """A choice of n actions, numbered 0 to n - 1. `names` say what each one does, for people."""

    def __init__(self, n: int, names: Sequence[str] = ()) -> None:
        if n < 1:
            raise ValueError("a Discrete space needs at least one choice")
        if names and len(names) != n:
            raise ValueError("give a name for every choice, or none")
        self.n = int(n)
        self.names = tuple(names)
        self.shape = ()

    def sample(self, rng: _random.Random | None = None) -> int:
        return (rng or _random).randrange(self.n)

    def contains(self, value) -> bool:
        return isinstance(value, int) and not isinstance(value, bool) and 0 <= value < self.n

    def __repr__(self) -> str:
        return f"Discrete({self.n})"


class Box:
    """A list of numbers, each between its low and high. A size of 3 with low=-1, high=1 is three numbers in -1..1."""

    def __init__(self, low: float | Sequence[float], high: float | Sequence[float], size: int | None = None,
                 names: Sequence[str] = ()) -> None:
        if size is None:
            size = len(low) if isinstance(low, Sequence) else len(high) if isinstance(high, Sequence) else 1
        self.low = [float(v) for v in low] if isinstance(low, Sequence) else [float(low)] * size
        self.high = [float(v) for v in high] if isinstance(high, Sequence) else [float(high)] * size
        if len(self.low) != size or len(self.high) != size:
            raise ValueError("low and high must have one number for each of the size")
        if any(lo > hi for lo, hi in zip(self.low, self.high)):
            raise ValueError("each low must be at most its high")
        if names and len(names) != size:
            raise ValueError("give a name for every number, or none")
        self.size = size
        self.shape = (size,)
        self.names = tuple(names)

    def sample(self, rng: _random.Random | None = None) -> list[float]:
        r = rng or _random
        return [r.uniform(lo if lo > -1e6 else -1.0, hi if hi < 1e6 else 1.0) for lo, hi in zip(self.low, self.high)]

    def clip(self, values: Sequence[float]) -> list[float]:
        return [min(max(float(v), lo), hi) for v, lo, hi in zip(values, self.low, self.high)]

    def contains(self, values) -> bool:
        try:
            return len(values) == self.size and all(lo <= v <= hi for v, lo, hi in zip(values, self.low, self.high))
        except TypeError:
            return False

    def __repr__(self) -> str:
        return f"Box(size={self.size})"
