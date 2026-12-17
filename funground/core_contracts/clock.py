"""One simulation clock (ADR-P2, proposed; lekhagar core-contracts 0b1c8c1).

**The frame decides how many steps run; it never decides how long a step is.**

::

    frame (any rate)                          the clock (fixed h)
    acc = min(acc + dt × scale, 8 h)           t₀ ──h──► t₁ ──h──► t₂ ...
    while acc ≥ h − 1e-9: step(); acc -= h     each step: domains advance to tₙ₊₁, then publish
    alpha = clamp(acc / h, 0, 1)               for drawing only: observations never blend

A domain is any object with ``advance_to(t)`` and ``publish() -> {name: value}`` (§ 8), and ``reset()`` if the
scene is to be reset. Time is ``t = n × h``, from the integer step count, never summed, so two runs agree to the bit
(§ 1).

What is here: §§ 1-3 (time, each frame, pause and single step, and ``reset`` for the whole scene), headless
``run``, and § 4's step order for domains (advance, then publish). Not yet: § 4's events and controllers, and § 6's links between domains; they follow the
first two domains that use them (circuits and physics).
"""
from __future__ import annotations

STEP = 1 / 60                       # seconds: the default h (§ 1)
CAP_STEPS = 8                       # at most this many steps in one frame (§ 2.1)
TOLERANCE = 1e-9                    # 60 frames of 1/60 s are exactly 60 steps (§ 2.3)


class Clock:
    """Fixed-step simulation time for one scene.

    ``step`` (h) is chosen at start and never changes during a run. ``scale`` slows or speeds the run: it scales the
    frame's time, never h, so a slowed run gives the same states, only later.
    """

    def __init__(self, step: float = STEP, scale: float = 1.0):
        if not step > 0:
            raise ValueError(f"a clock's step must be more than 0 seconds (it is {step!r})")
        self._h = float(step)
        self.scale = scale
        self.n = 0                              # steps taken
        self.acc = 0.0                          # time owed to the simulation, under one step after each tick
        self.alpha = 0.0                        # how far between the last two published states to draw (§ 4)
        self.paused = False
        self.dropped_seconds = 0.0              # frame time the cap cut off: dropped, never queued (§ 2.2)
        self._published: dict = {}              # id(domain) -> its last publish(): a domain need not be hashable
        self._domains: list = []

    # --- time (§ 1) ---------------------------------------------------------------------------------------------
    @property
    def h(self) -> float:
        """The step, in seconds."""
        return self._h

    @property
    def t(self) -> float:
        """Simulation time in seconds: ``n × h``, never a running sum."""
        return self.n * self._h

    @property
    def scale(self) -> float:
        """How fast simulation time runs against the frame's: 1 real time, 0.5 slow motion, 0 frozen."""
        return self._scale

    @scale.setter
    def scale(self, value: float) -> None:
        if not value >= 0:
            raise ValueError(f"a clock's scale must be 0 or more (it is {value!r}): time does not run backwards")
        self._scale = float(value)

    # --- domains (§ 8) ------------------------------------------------------------------------------------------
    def add(self, domain) -> None:
        """Step ``domain`` with this clock. It needs ``advance_to(t)`` and ``publish()``."""
        for call in ("advance_to", "publish"):
            if not callable(getattr(domain, call, None)):
                raise TypeError(f"a clock's domain needs {call}(); {type(domain).__name__} has none")
        if not any(d is domain for d in self._domains):
            self._domains.append(domain)

    @property
    def domains(self) -> tuple:
        return tuple(self._domains)

    def latest(self, domain) -> dict:
        """What ``domain`` published at the last step (empty before the first)."""
        return self._published.get(id(domain), {})

    # --- each frame (§ 2) ---------------------------------------------------------------------------------------
    def tick(self, frame_seconds: float) -> tuple[int, float]:
        """Hand the clock one frame's time. Runs 0 to 8 steps; returns (steps, alpha). Paused: no steps, alpha 1."""
        if self.paused:
            self.acc, self.alpha = 0.0, 1.0
            return 0, self.alpha
        wanted = self.acc + max(0.0, frame_seconds) * self.scale
        cap = CAP_STEPS * self._h
        if wanted > cap:                        # the cap comes before stepping
            self.dropped_seconds += wanted - cap
        self.acc = min(wanted, cap)
        steps = 0
        while self.acc >= self._h - TOLERANCE:
            self._step()
            self.acc -= self._h
            steps += 1
        if self.acc < TOLERANCE:                # rounding left by the subtractions is nothing owed: after a capped
            self.acc = 0.0                      # frame the remainder is 0, not a fraction (§ 2.1)
        self.alpha = min(max(self.acc / self._h, 0.0), 1.0)
        return steps, self.alpha

    # --- pause and single step (§ 3) ----------------------------------------------------------------------------
    def pause(self) -> None:
        """No steps run until ``resume``; the newest published state is drawn (alpha 1), so nothing jumps back."""
        self.paused, self.acc, self.alpha = True, 0.0, 1.0

    def resume(self) -> None:
        self.paused = False

    def step(self) -> None:
        """One full step, paused or not: the step button. Running, it leaves ``acc`` as it was, so the step is taken
        on top of what the next frame owes, never in place of it."""
        self._step()
        self.alpha = 1.0

    def run(self, seconds: float) -> int:
        """Headless (tests, learning loops, "run for 10 s"): ``round(seconds / h)`` steps, no frames, no cap.

        It ignores ``paused``: a headless run never stops for a pause, which only holds back frames (tick)."""
        count = round(seconds / self._h)
        for _ in range(count):
            self._step()
        return count

    # --- reset the whole scene (ADR-P2 § 3, added 16 Dec) ---------------------------------------------------------
    def reset(self) -> None:
        """Back to t = 0, every domain with it: the scene's "start again".

        Every domain must have ``reset()``; if one has none, nothing changes and TypeError names it, because a scene
        reset by halves (a circuit at 0 s, a world still at 3.2 s) is worse than a refusal. Then ``n``, ``acc`` and
        ``dropped_seconds`` go to 0, each domain resets in the order it was added and publishes its state at t = 0
        (so ``latest`` is never a state from before the reset), and ``alpha`` is 1. ``paused``, ``scale`` and ``h``
        stay as they were: a reset is not a resume."""
        for domain in self._domains:
            if not callable(getattr(domain, "reset", None)):
                raise TypeError(f"the clock cannot reset: {type(domain).__name__} has no reset(), so nothing was reset")
        self.n, self.acc, self.dropped_seconds = 0, 0.0, 0.0
        for domain in self._domains:
            domain.reset()
        self._published = {id(domain): domain.publish() for domain in self._domains}
        self.alpha = 1.0

    # --- one step (§ 4) -----------------------------------------------------------------------------------------
    def _step(self) -> None:
        self.n += 1
        t = self.t
        for domain in self._domains:            # each on what the others published at tₙ
            domain.advance_to(t)
        for domain in self._domains:            # states at tₙ₊₁: one value per quantity, overwritten
            self._published[id(domain)] = domain.publish()
