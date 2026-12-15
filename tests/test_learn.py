"""The learning layer: spaces, the Gymnasium-shaped API, determinism, the learners and the player."""
import os

os.environ.setdefault("FUNGROUND_HEADLESS", "1")

import pytest

from funground_physics.learn import (ENVIRONMENTS, Balance, Box, Discrete, LinearPolicy, Player, cross_entropy,
                                     evaluate, hill_climb, make, q_learning, random_search, run_episode)


def test_spaces_sample_and_contain():
    d = Discrete(3, names=("a", "b", "c"))
    assert d.contains(2) and not d.contains(3) and not d.contains(True)
    b = Box(-1, 1, 2)
    assert b.contains([0.5, -1]) and not b.contains([2, 0]) and not b.contains(3)
    assert b.clip([5, -5]) == [1, -1]
    assert all(b.contains(b.sample()) for _ in range(20))
    with pytest.raises(ValueError):
        Box([0, 1], [1], 2)


@pytest.mark.parametrize("name", list(ENVIRONMENTS))
def test_every_environment_follows_the_gymnasium_shape(name):
    env = make(name)
    obs, info = env.reset(seed=3)
    assert isinstance(info, dict) and len(obs) == env.observation_space.size
    for _ in range(20):
        obs, reward, terminated, truncated, info = env.step(env.action_space.sample(env.random))
        assert len(obs) == env.observation_space.size
        assert isinstance(reward, float) and isinstance(terminated, bool) and isinstance(truncated, bool)
        if terminated or truncated:
            break


@pytest.mark.parametrize("name", list(ENVIRONMENTS))
def test_the_same_seed_gives_the_same_episode(name):
    def episode():
        env = make(name)
        obs, _ = env.reset(seed=11)
        trace = [obs]
        actions = __import__("random").Random(5)
        for _ in range(40):
            obs, reward, terminated, truncated, _ = env.step(env.action_space.sample(actions))
            trace.append(obs + [reward])
            if terminated or truncated:
                break
        return trace, env.world.state_hash()
    assert episode() == episode()


def test_episodes_are_cut_at_max_steps():
    env = make("reacher")
    env.reset(seed=0)
    for i in range(env.max_steps):
        _, _, terminated, truncated, _ = env.step([0, 0])
    assert truncated and not terminated


def test_bad_actions_are_refused():
    env = Balance()
    env.reset(seed=0)
    with pytest.raises(ValueError):
        env.step(5)
    with pytest.raises(RuntimeError):
        Balance().step(1)


def test_balance_is_solvable_by_a_simple_rule():
    def rule(o):
        x, v, a, s = o
        return 2 if 3 * a + s + 0.3 * x + 0.5 * v > 0 else 0
    assert evaluate(Balance(), rule, episodes=3) == 500


def test_linear_policy_shapes_and_saving(tmp_path):
    env = Balance()
    p = LinearPolicy.for_env(env)
    assert p.size == 3 * 5 and p([0, 0, 0, 0]) in (0, 1, 2)
    cont = LinearPolicy.for_env(make("drone"), [0.1] * 16)
    assert all(0 <= a <= 1 for a in cont([0] * 7))
    path = tmp_path / "w.json"
    p.weights[0] = 1.5
    p.save(str(path))
    assert LinearPolicy.load(str(path), env).weights == p.weights
    with pytest.raises(ValueError):
        LinearPolicy.for_env(env, [0.0])


def test_learners_improve_on_doing_nothing():
    env = Balance()
    nothing = evaluate(env, lambda o: 1, episodes=2)
    assert evaluate(env, random_search(env, tries=15, episodes=1), episodes=2) > nothing
    assert evaluate(env, hill_climb(env, rounds=15, episodes=1), episodes=2) >= nothing


def test_cross_entropy_learns_to_balance():
    env = Balance()
    agent = cross_entropy(env, generations=6, population=20, elite=5, episodes=2, seed=2)
    assert evaluate(env, agent, episodes=3, seed=500) > 150


def test_q_learning_fills_its_table():
    env = Balance()
    scores = []
    q = q_learning(env, episodes=30, progress=lambda e, total, table: scores.append(total))
    assert len(scores) == 30 and len(q.table) > 10
    assert q([0, 0, 0, 0]) in (0, 1, 2)
    with pytest.raises(ValueError):
        q_learning(make("reacher"), episodes=1)


def test_the_player_runs_episodes_in_a_sketch(tmp_path):
    import funground as f
    f.size(600, 400)
    player = Player(Balance(), policy=lambda o: 1, seed=0, pause_between=0.1)
    for _ in range(200):
        player.draw(1 / 60)
    assert player.results and player.episode >= 1
    f.save(str(tmp_path / "frame.png"))


def test_random_and_keyboard_players():
    for name in ENVIRONMENTS:
        for policy in ("random", None):
            player = Player(make(name), policy=policy, seed=1)
            player.advance(0.5)
            assert player.env.steps > 0


def test_as_gymnasium_when_available():
    gymnasium = pytest.importorskip("gymnasium")
    pytest.importorskip("numpy")
    env = make("drone").as_gymnasium()
    assert isinstance(env, gymnasium.Env)
    obs, _ = env.reset(seed=1)
    assert obs.shape == (7,) and env.action_space.shape == (2,)
    obs, reward, terminated, truncated, _ = env.step(env.action_space.sample())
    from gymnasium.utils.env_checker import check_env
    check_env(make("balance").as_gymnasium(), skip_render_check=True)


def test_reach3d_can_be_solved_by_a_simple_controller():
    pytest.importorskip("mujoco")
    from funground_physics.learn import Reach3D

    def by_hand(o):
        clip = lambda v: max(-1.0, min(1.0, v))
        return [clip(4 * o[6]), clip(-3 * o[8]), clip(3 * o[7])]

    env = Reach3D()
    env.reset(seed=5)
    start = env.info()["distance"]
    obs = env.observe()
    for _ in range(150):
        obs, _, _, _, info = env.step(by_hand(obs))
    assert info["distance"] < min(0.2, start)
