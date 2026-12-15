# 18 · Gymnasium and bigger learners (no window).
#
# Gymnasium is the standard Python interface for RL environments, and libraries such as Stable-Baselines3
# train any environment that speaks it. Every environment here has Gymnasium's shape already (reset, step,
# observation_space, action_space); env.as_gymnasium() gives a real gymnasium.Env, checked by Gymnasium's
# own env_checker. Needs: pip install "funground-physics[learn]"  (and stable-baselines3 for part 3).
#
# Run it from a terminal: python 18_gymnasium.py

from gymnasium.utils.env_checker import check_env

from funground_physics.learn import make

# 1. Wrap and check.
env = make("drone").as_gymnasium()
check_env(env)
print("observation space:", env.observation_space)
print("action space:     ", env.action_space)

# 2. The usual loop, with random actions.
observation, info = env.reset(seed=0)
total = 0.0
for step in range(600):
    observation, reward, terminated, truncated, info = env.step(env.action_space.sample())
    total += reward
    if terminated or truncated:
        break
print(f"a random drone pilot scored {total:.1f} in {step + 1} steps")

# 3. Train with Stable-Baselines3's PPO (proximal policy optimisation, a neural-network learner), if installed.
try:
    from stable_baselines3 import PPO
except ImportError:
    print("pip install stable-baselines3 to train with PPO")
else:
    model = PPO("MlpPolicy", env, verbose=0, seed=0)
    model.learn(total_timesteps=50_000)                 # a few minutes on a laptop
    observation, info = env.reset(seed=1)
    total = 0.0
    while True:
        action, _ = model.predict(observation, deterministic=True)
        observation, reward, terminated, truncated, info = env.step(action)
        total += reward
        if terminated or truncated:
            break
    print(f"after PPO training it scored {total:.1f}")
