# 17 · Make your own environment: a soft landing.
#
# Any physics scene can become something to learn. Subclass Environment and fill in five methods:
#   build(world)  - make the scene (use self.random for anything random, so a seed repeats an episode)
#   act(action)   - turn the agent's action into forces;   observe() - the numbers the agent sees
#   reward()      - the number to make large;               done()    - has the episode ended early?
# Here a lander starts high up, drifting, and must land gently on the pad. Its two actions are its main
# engine (up) and its side jets, each from -1 to 1. The reward is shaped (built to guide learning): each step
# pays for getting closer to resting on the pad, and touching down pays +10 if gentle and on the pad, else -10.
# The script trains it with the cross-entropy method (about half a minute), then shows the result.
# Ideas: add wind (a sideways thrust), make the pad move, give it fuel that runs out.

import math

import funground as f
from funground_physics.learn import Box, Environment, Player, cross_entropy, evaluate


class Lander(Environment):
    name = "lander"
    max_steps = 300
    width, height = 600, 400
    GROUND = 370                                          # the ground's top edge, in pixels

    def __init__(self):
        super().__init__()
        self.action_space = Box(-1, 1, 2, names=("main engine", "side jets"))
        self.observation_space = Box(-5, 5, 4, names=("pad dx", "height", "speed x", "speed y"))

    def build(self, world):
        world.box(self.width / 2, self.GROUND + 15, self.width, 30, fixed=True)        # the ground
        self.pad_x = self.random.uniform(150, 450)
        self.lander = world.box(self.random.uniform(80, 520), 60, 36, 24, friction=1.0)
        self.lander.keep_upright()                         # no tipping, to keep the first version simple
        self.lander.fill = "slategray"
        self.lander.push(self.random.uniform(-80, 80), 0)
        self.result = None                                 # "landed" or "crashed" once it touches down
        self.last_closeness = self.closeness()
        self.flame = (0.0, 0.0)

    def act(self, action):
        up = (action[0] + 1) / 2                           # -1..1 becomes 0..1: an engine cannot pull down
        side = action[1]
        self.flame = (up, side)
        self.lander.thrust(side * 300, -up * 900)          # gravity is 490 px/s^2, so full power climbs

    def observe(self):
        vx, vy = self.lander.velocity
        return [(self.pad_x - self.lander.x) / 300, (self.GROUND - self.lander.y) / 300, vx / 300, vy / 300]

    def closeness(self):
        """Higher the nearer it is to resting on the pad: near it, low down and slow."""
        vx, vy = self.lander.velocity
        return -(abs(self.pad_x - self.lander.x) + (self.GROUND - self.lander.y) + abs(vx) + abs(vy)) / 100

    def reward(self):
        if self.result is None and self.lander.y > self.GROUND - 14:                  # touching down
            gentle = self.lander.speed < 120
            on_pad = abs(self.lander.x - self.pad_x) < 40
            self.result = "landed" if gentle and on_pad else "crashed"
            return 10.0 if self.result == "landed" else -10.0
        # Reward each step for getting closer: the change in closeness since the last step. Hovering earns
        # nothing, so the agent must come down; a sum of changes cannot be gamed by going back and forth.
        now = self.closeness()
        gained, self.last_closeness = now - self.last_closeness, now
        return gained

    def done(self):
        return self.result is not None or not (0 < self.lander.x < self.width) or self.lander.y < -200

    def draw_extras(self):
        f.no_stroke()
        f.fill("orange")
        f.rect(self.pad_x - 40, self.GROUND - 4, 80, 6)                 # the pad
        up, side = self.flame
        if up > 0.05 and self.result is None:
            f.fill(255, 140, 0, 200)
            f.triangle(self.lander.x - 8, self.lander.y + 12, self.lander.x + 8, self.lander.y + 12,
                       self.lander.x, self.lander.y + 12 + 30 * up)
        if self.result:
            f.fill("black")
            f.text_size(20)
            f.text(self.result, self.pad_x - 30, self.GROUND - 60)


env = Lander()
policy = cross_entropy(env, generations=15, population=30, elite=6, episodes=3,
                       progress=lambda g, best, p: print(f"generation {g + 1}: best {best:.1f}"))
print("on 10 new episodes:", evaluate(env, policy, episodes=10, seed=500))
player = Player(env, policy, seed=500)


def setup():
    f.size(env.width, env.height)


def draw():
    player.draw()


f.run()
