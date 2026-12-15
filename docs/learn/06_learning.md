# 6. Learning agents

<p><img src="../images/13_balance_by_hand.png" width="32%"> <img src="../images/16_q_learning.png" width="32%">
<img src="../images/19_reach_in_3d.png" width="30%"></p>

Examples 13 – 19. A physics world is a fine place to *learn by trying*: try something, see how it went, try
something a little better. This is *reinforcement learning* (RL).

## The loop

```
          ┌───────────── observation (numbers: what the agent can see) ◀──────────┐
          │                                                                        │
          ▼                                                                        │
     ┌─────────┐   action (what it does: push left, motor speeds...)   ┌───────────────────┐
     │  agent  │ ─────────────────────────────────────────────────────▶ │   environment     │
     │ (policy)│ ◀───────────────────────────────────────────────────── │ (a physics world) │
     └─────────┘   reward (one number: how well that went; more = better) └───────────────────┘
```

* The **environment** is a physics world plus rules: what the agent sees, what it can do, how it is scored.
* The **agent** chooses actions with a **policy**: a function from observation to action.
* An **episode** is one go, from `reset()` until it ends: the pole falls (*terminated*), or time runs out
  (*truncated*). Its *return* is the total reward.
* **Learning** means changing the policy so the return grows.

```python
from funground_physics.learn import Balance

env = Balance()
observation, info = env.reset(seed=1)        # the same seed gives the same episode
while True:
    action = my_policy(observation)
    observation, reward, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        break
print(env.total_reward)
```

This is the shape of [Gymnasium](https://gymnasium.farama.org), the standard for RL in Python, so what you
learn here carries over.

## The environments

| Name | The task | Observation | Action |
|---|---|---|---|
| `balance` | keep a pole upright on a cart | cart position and speed, pole angle and spin | push left / nothing / right |
| `drone` | fly a two-rotor drone to a target and hover | where the target is, speed, tilt, spin | each rotor's power, 0 to 1 |
| `reacher` | touch a target with a two-joint arm | joint angles and speeds, where the target is | each joint's motor speed |
| `crawler` | crawl as far right as possible | body tilt, height and speed, leg angles | each leg's motor speed |
| `reach3d` | touch a ball with a three-joint 3D arm | joint angles and speeds; turn, reach and climb to the target | each joint's motor speed |

`make("drone")` makes one by name. Play any of them yourself:
`python -m funground_physics.learn drone keys` (or `random`, or `train`).

## Step 1: be the agent (example 13)

Balance the pole with the arrow keys. You *are* the policy. Notice what you look at - the lean, and how
fast it is falling - and what you do about it.

## Step 2: write a policy (example 14)

A rule of thumb, written as code: "push towards where the pole is leaning or falling":

```python
def my_policy(observation):
    position, speed, angle, spin = observation
    score = 1.0 * angle + 0.5 * spin
    return 2 if score > 0 else 0              # 2 = push right, 0 = push left
```

That rule - weigh each number, add them up, act on the total - is a **linear policy**. Its *weights*
(1.0 and 0.5) decide everything. The question for learning becomes: which weights?

## Step 3: let the computer find the weights

**Random search** tries random weights and keeps the best. Simple, slow.

**Hill climbing** starts somewhere, tries a small random change, and keeps it if it does better.

**The cross-entropy method** (CEM, example 15) breeds weights:

```
 generation 1:  30 random policies ──▶ play ──▶ keep the best 6 ("elite") ──▶ new guess = their average
                                                                              new spread = how they differ
 generation 2:  30 policies near the new guess ──▶ play ──▶ keep the best 6 ──▶ ...
                (the spread shrinks as the elite agree: the search narrows onto what works)
```

```python
from funground_physics.learn import cross_entropy, evaluate
policy = cross_entropy(env, generations=12)       # a few seconds
print(evaluate(env, policy, episodes=5))          # 500.0: the pole never falls
policy.save("balance.json")                       # LinearPolicy.load("balance.json", env) brings it back
```

**Q-learning** (example 16) learns from every step instead of whole episodes. It keeps a table: for each
*situation* (the observation rounded into a few *bins*) and each action, a guess of all the reward still to
come - its *Q-value*. After each step:

```
 Q[situation, action]  ←  nudged towards  reward + 0.99 × (best Q of the next situation)
```

The 0.99 is the *discount*: reward soon counts a little more than reward later. It mostly picks the action
with the best Q-value, but sometimes acts at random to *explore*. It needs discrete actions (a few choices).

## Step 4: your own environment (example 17)

Subclass `Environment` and fill in five methods. The lander in example 17:

```python
class Lander(Environment):
    def build(self, world):   ...   # make the scene; use self.random for anything random
    def act(self, action):    ...   # turn the action into thrust
    def observe(self):        ...   # the numbers the agent sees, roughly between -1 and 1
    def reward(self):         ...   # the score for this step
    def done(self):           ...   # ended early? (landed or crashed)
```

Three tips that decide whether learning works:

1. **Observe what matters, in a helpful frame.** Divide numbers so they sit roughly between -1 and 1.
   Give "how far to the target" rather than two raw positions.
2. **Shape the reward.** A reward only at the very end ("landed: +10") gives a learner nothing to go on
   until it lands by luck. Rewarding each step for *getting closer* guides it there. Example 17 pays the
   change in closeness, so hovering in place earns nothing.
3. **Keep the action simple.** A few motors, each from -1 to 1.

## Step 5: bigger learners (example 18)

A linear policy can only learn simple rules. The 3D arm (example 19) shows its limit: each joint's best
move depends on the others, and a hand-written controller beats the learned one. *Neural-network* learners
such as PPO (proximal policy optimisation) learn rules of any shape; they need many more steps.
`env.as_gymnasium()` gives a real Gymnasium environment for libraries like Stable-Baselines3:

```python
from stable_baselines3 import PPO
model = PPO("MlpPolicy", make("drone").as_gymnasium())
model.learn(total_timesteps=50_000)
```

## What the examples measured

| Example | Before learning | After | Time |
|---|---|---|---|
| 15: balance, CEM | 9 – 40 | 500 (perfect) | ~3 s |
| 16: balance, Q-learning | ~20 | 500 | ~4 s |
| 17: lander, CEM | crashes | lands 20 times in 20 | ~5 s |
| 19: 3D reach, CEM | −267 | about −100 (hand-written: −41) | ~30 s |

**In short:** an agent's policy turns observations into actions; the environment answers with a reward;
learning means finding a policy with a bigger total. Try it by hand, write a rule, then let CEM or
Q-learning find better ones; make your own environment with five methods; use Gymnasium for big learners.
