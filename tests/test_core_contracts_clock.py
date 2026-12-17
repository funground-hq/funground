"""ADR-P2 (proposed): one simulation clock. Its unit tests, as the ADR lists them, and the rules of §§ 1-4."""
from __future__ import annotations

import random

import pytest

from funground.core_contracts import CAP_STEPS, Clock

H = 1 / 60


class Recorder:
    """A domain that keeps every time it was asked to reach, and publishes how many steps it has taken."""

    def __init__(self):
        self.times = []

    def advance_to(self, t):
        self.times.append(t)

    def publish(self):
        return {"steps": len(self.times), "time": self.times[-1]}


def clock_with_domain(**kw):
    clock, domain = Clock(**kw), Recorder()
    clock.add(domain)
    return clock, domain


def test_sixty_frames_of_a_sixtieth_are_exactly_sixty_steps():
    clock, _ = clock_with_domain()
    assert sum(clock.tick(H)[0] for _ in range(60)) == 60
    assert clock.n == 60


def test_a_one_second_frame_runs_eight_steps_and_drops_the_rest():
    clock, _ = clock_with_domain()
    steps, alpha = clock.tick(1.0)
    assert steps == CAP_STEPS == 8
    assert clock.dropped_seconds == pytest.approx(1 - 8 * H)
    assert clock.acc == 0.0 and alpha == 0.0           # the remainder after an overflow is 0, not a fraction


def test_paused_alpha_is_one_and_nothing_is_owed():
    clock, domain = clock_with_domain()
    clock.tick(H * 1.5)
    clock.pause()
    assert (clock.acc, clock.alpha) == (0.0, 1.0)
    assert clock.tick(0.5) == (0, 1.0)
    assert len(domain.times) == 1


def test_step_while_paused_advances_by_one():
    clock, domain = clock_with_domain()
    clock.pause()
    clock.step()
    assert clock.n == 1 and domain.times == [H] and clock.alpha == 1.0
    clock.resume()
    assert clock.tick(H)[0] == 1


def test_time_is_n_times_h_exactly_after_a_million_steps():
    clock = Clock()
    clock.run(1_000_000 * H)
    assert clock.n == 1_000_000
    assert clock.t == 1_000_000 * H                    # exact: a product, never a sum


def test_the_frame_rate_never_changes_which_times_a_domain_reaches():
    seen = []
    rng = random.Random(1)
    jittery = [rng.uniform(0.003, 0.05) for _ in range(200)]
    for frames in ([1 / 30] * 60, [1 / 60] * 120, [1 / 144] * 288, jittery):
        clock, domain = clock_with_domain()
        for dt in frames:
            clock.tick(dt)
        seen.append(domain.times[:118])
    assert all(times == seen[0] for times in seen)
    assert seen[0] == [n * H for n in range(1, 119)]


def test_alpha_is_the_share_of_a_step_owed_and_scale_slows_without_changing_h():
    clock, domain = clock_with_domain(scale=0.5)
    steps, alpha = clock.tick(H * 1.5)                 # 0.75 h owed
    assert steps == 0 and alpha == pytest.approx(0.75)
    steps, _ = clock.tick(H * 1.5)                     # 1.5 h owed: one step, 0.5 h left
    assert steps == 1 and clock.alpha == pytest.approx(0.5) and domain.times == [H]


def test_each_step_advances_every_domain_then_publishes():
    clock = Clock()
    a, b = Recorder(), Recorder()
    clock.add(a)
    clock.add(b)
    clock.add(a)                                       # adding twice steps it once
    clock.run(3 * H)
    assert a.times == b.times == [H, 2 * H, 3 * H]
    assert clock.latest(a) == {"steps": 3, "time": 3 * H}
    assert clock.latest(Recorder()) == {}


def test_a_domain_need_not_be_hashable():
    class Unhashable(Recorder):
        __hash__ = None
    clock, d = Clock(), Unhashable()
    clock.add(d)
    clock.step()
    assert clock.latest(d)["steps"] == 1


def test_what_is_not_a_domain_or_a_step_is_refused():
    with pytest.raises(TypeError, match="advance_to"):
        Clock().add(object())
    with pytest.raises(ValueError, match="more than 0"):
        Clock(step=0)
    with pytest.raises(ValueError, match="0 or more"):
        Clock(scale=-1)
    clock = Clock()
    with pytest.raises(ValueError, match="0 or more"):
        clock.scale = -0.5


def test_a_step_while_running_is_on_top_of_what_the_frame_owes():
    clock, domain = clock_with_domain()
    clock.tick(H / 2)
    clock.step()
    assert clock.n == 1 and clock.acc == pytest.approx(H / 2)
    assert clock.tick(H / 2)[0] == 1 and clock.n == 2


def test_the_clock_is_not_on_f_and_imports_no_engine():
    import funground as f
    assert not hasattr(f, "Clock")
    import funground.core_contracts.clock as module
    source = open(module.__file__, encoding="utf-8").read()
    imports = [line for line in source.splitlines() if line.startswith(("import ", "from "))]
    assert imports == ["from __future__ import annotations"]


# --- reset (§ 3) ---------------------------------------------------------------------------------------------------

class Resettable:
    """A domain with a state that depends on every step it took: a sum of the times it reached."""

    def __init__(self, start=0.0):
        self.start = start
        self.reset()

    def reset(self):
        self.times, self.total = [], self.start

    def advance_to(self, t):
        self.times.append(t)
        self.total += t * t / 3                    # floating-point arithmetic that a stray step would show in

    def publish(self):
        return {"total": self.total, "steps": len(self.times)}


def test_after_reset_time_is_zero_and_every_latest_is_the_t0_publish():
    clock = Clock()
    first, second = Resettable(), Resettable(start=5.0)
    clock.add(first)
    clock.add(second)
    clock.run(1.5)
    clock.tick(1 / 120)
    clock.reset()
    assert clock.t == 0 and clock.n == 0 and clock.acc == 0.0 and clock.alpha == 1.0
    assert clock.latest(first) == {"total": 0.0, "steps": 0}
    assert clock.latest(second) == {"total": 5.0, "steps": 0}


def test_reset_mid_run_then_run_2_is_a_fresh_clock_s_run_2_bit_for_bit():
    used, fresh = Clock(), Clock()
    a, b = Resettable(), Resettable()
    used.add(a)
    fresh.add(b)
    for _ in range(37):
        used.tick(1 / 50)                          # frames that leave something owed
    used.reset()
    used.run(2)
    fresh.run(2)
    assert used.n == fresh.n and used.t == fresh.t
    assert a.times == b.times                      # the same times, to the bit
    assert used.latest(a) == fresh.latest(b)
    assert used.latest(a)["total"].hex() == fresh.latest(b)["total"].hex()


def test_reset_order_is_every_reset_then_every_publish_in_the_order_added():
    calls = []

    class Logged(Resettable):
        def __init__(self, name):
            self.name = name
            super().__init__()

        def reset(self):
            calls.append(("reset", getattr(self, "name", "?")))
            super().reset()

        def publish(self):
            calls.append(("publish", self.name))
            return super().publish()

    clock = Clock()
    for name in "xyz":
        clock.add(Logged(name))
    calls.clear()
    clock.reset()
    assert calls == [("reset", "x"), ("reset", "y"), ("reset", "z"),
                     ("publish", "x"), ("publish", "y"), ("publish", "z")]


def test_a_domain_without_reset_is_refused_and_nothing_changes():
    clock = Clock()
    able, unable = Resettable(), Recorder()
    clock.add(able)
    clock.add(unable)
    clock.run(1)
    clock.tick(1 / 120)
    clock.tick(10)                                 # dropped_seconds > 0
    before = (clock.n, clock.acc, clock.alpha, clock.dropped_seconds, clock.latest(able), clock.latest(unable),
              list(able.times), able.total)
    with pytest.raises(TypeError, match="Recorder has no reset"):
        clock.reset()
    after = (clock.n, clock.acc, clock.alpha, clock.dropped_seconds, clock.latest(able), clock.latest(unable),
             list(able.times), able.total)
    assert after == before


def test_a_paused_clock_stays_paused_and_scale_h_stay_as_they_were():
    clock = Clock(step=1 / 30, scale=0.5)
    clock.add(Resettable())
    clock.run(1)
    clock.tick(10)
    clock.pause()
    clock.reset()
    assert clock.paused and clock.scale == 0.5 and clock.h == 1 / 30
    assert clock.dropped_seconds == 0.0
    assert clock.tick(1) == (0, 1.0) and clock.n == 0   # still paused: a frame takes no step


def test_reset_with_no_domains_just_restarts_time():
    clock = Clock()
    clock.run(3)
    clock.reset()
    assert clock.t == 0 and clock.domains == ()
