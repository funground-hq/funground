# Same checks run natively and in Pyodide. Prints one JSON line.
import json, time, sys
t0 = time.perf_counter()
import mujoco
import_s = time.perf_counter() - t0
XML = '<mujoco><worldbody><geom type="plane" size="1 1 .1"/><body pos="0 0 1"><freejoint/><geom type="sphere" size=".1"/></body></worldbody></mujoco>'
m = mujoco.MjModel.from_xml_string(XML)
d = mujoco.MjData(m)
for _ in range(500):
    mujoco.mj_step(m, d)
ball = [float(x) for x in d.qpos]
ball_hex = [x.hex() for x in ball]

# MjSpec path: build a model in code, compile, step.
spec = mujoco.MjSpec()
spec.worldbody.add_geom(type=mujoco.mjtGeom.mjGEOM_PLANE, size=[2, 2, .1])
b = spec.worldbody.add_body(name="box", pos=[0, 0, .5])
b.add_freejoint()
b.add_geom(type=mujoco.mjtGeom.mjGEOM_BOX, size=[.1, .1, .1], rgba=[1, 0, 0, 1])
p = spec.worldbody.add_body(name="pend", pos=[.5, 0, 1])
p.add_joint(type=mujoco.mjtJoint.mjJNT_HINGE, axis=[0, 1, 0])
p.add_geom(type=mujoco.mjtGeom.mjGEOM_CAPSULE, fromto=[0, 0, 0, .3, 0, 0], size=[.03, 0, 0])
sm = spec.compile()
sd = mujoco.MjData(sm)
for _ in range(1000):
    mujoco.mj_step(sm, sd)
spec_qpos = [float(x) for x in sd.qpos]
xml_back = len(spec.to_xml())

# Timing: a heavier scene (20 free spheres + boxes), ms per mj_step.
parts = ['<mujoco><option timestep="0.002"/><worldbody><geom type="plane" size="3 3 .1"/>']
for i in range(20):
    parts.append(f'<body pos="{(i%5)*.25-.5} {(i//5)*.25-.5} {0.3+i*0.05}"><freejoint/><geom type="{"sphere" if i%2 else "box"}" size=".08 .08 .08"/></body>')
parts.append('</worldbody></mujoco>')
hm = mujoco.MjModel.from_xml_string("".join(parts)); hd = mujoco.MjData(hm)
N = 2000
t = time.perf_counter()
for _ in range(N):
    mujoco.mj_step(hm, hd)
heavy_ms = (time.perf_counter() - t) * 1000 / N
t = time.perf_counter()
for _ in range(N):
    mujoco.mj_step(m, d)
ball_ms = (time.perf_counter() - t) * 1000 / N
heavy_hash = sum(float(x) for x in hd.qpos)

# Error path: a bad XML must raise a Python exception, not abort.
try:
    mujoco.MjModel.from_xml_string("<mujoco><worldbody><geom type='nope'/></worldbody></mujoco>")
    err = "no exception"
except Exception as e:
    err = type(e).__name__

print(json.dumps(dict(version=mujoco.__version__, platform=sys.platform, import_s=round(import_s, 3),
    ball_qpos=ball, ball_qpos_hex=ball_hex, spec_qpos=spec_qpos, spec_xml_chars=xml_back,
    ms_per_step_ball=round(ball_ms, 5), ms_per_step_20bodies=round(heavy_ms, 5), heavy_hash=heavy_hash.hex(),
    ncon_heavy=int(hd.ncon), bad_xml=err)))
