# Glossary

| Word | Meaning |
|---|---|
| action | what an agent does at one step: a choice, or numbers such as motor speeds |
| agent | the thing that acts and learns, through its policy |
| axis | a direction a 3D joint turns about or slides along |
| body | a thing in the world that can move, turn and collide; made of one or more shapes |
| bullet | a fast body checked along its whole path each step, so it cannot pass through thin things |
| bounce | how much speed a body keeps after a hit: 0 none, 1 all (also called restitution) |
| convex | without dents: a straight line between two points inside stays inside |
| convex hull | the convex shape round a solid, as cling film stretched round it |
| convex pieces | convex shapes that together make a dented solid, so that it collides as it looks (`collide="pieces"`) |
| voxel | a small cube of a 3D grid, the 3D cousin of a pixel |
| cross-entropy method (CEM) | learning by sampling many policies, keeping the best and sampling near them again |
| CSG | constructive solid geometry: making solids by adding and cutting simple ones |
| damping | how quickly a spring's or a body's motion dies away |
| density | mass for a given size: in 2D kg per square metre, in 3D kg per cubic metre (1 means water) |
| discount | how much less reward later counts than reward now (0.99 a step) |
| drag | air resistance on a body |
| elite | in CEM, the best few of a generation |
| engine (physics) | the program that works out motion: Box2D for 2D, MuJoCo for 3D |
| environment | a world plus rules: what an agent sees, does, and is scored on |
| episode | one go at a task, from reset until it ends |
| explore | in learning, try an action other than the best known, to find out more |
| fixed body | never moves: floors, walls |
| fixed step | the engine moves time on in equal small steps (1/60 s), whatever the frame rate |
| friction | how much surfaces grip as they rub: 0 ice, 1 rubber |
| gravity | the pull every body feels; 9.8 m/s² on Earth |
| Gymnasium | the standard Python interface for RL environments |
| hinge | a joint that pins two bodies at one point, letting them turn about it |
| joint | a rule tying two bodies together |
| layer | a named group of bodies; layers can be set to pass through each other |
| linear policy | scores each action as a weighted sum of the observation, picks the best |
| mass | how hard a body is to speed up, in kilograms |
| mesh | a solid described by its corners (vertices) and triangle faces |
| motor | a joint that drives itself, towards a speed or an angle, with limited strength |
| observation | the numbers an agent sees at one step |
| policy | a rule turning an observation into an action |
| push | a sudden change of a body's velocity |
| Q-value | in Q-learning, the guessed total future reward of an action in a situation |
| ray | a line from a point; the world reports the first body it meets |
| reinforcement learning (RL) | learning to act by trial, from rewards |
| reward | the number that says how well a step went: more is better |
| return | the total reward of an episode |
| scale | pixels to one metre in a 2D world (50 by default) |
| scripted body | moves only as code says (sets its velocity); not pushed by others |
| seed | a number that fixes the random choices, so a run can be repeated exactly |
| sensor | a shape that notices what enters it but pushes nothing away |
| shaping (reward) | designing per-step rewards that guide a learner towards the goal |
| snapshot | a saved moment of the world, to restore later |
| strength | the most force (or turning force) a motor may use |
| terminated / truncated | an episode ended by the task (fell, landed) / by running out of time |
| thrust | a steady acceleration applied for one frame: an engine, wind |
| velocity | speed with a direction: (sideways, down) in px/s in 2D, (x, y, z) in m/s in 3D |
