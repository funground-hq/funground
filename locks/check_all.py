"""The integrated environment's first check (S-488): every library and every engine loads in one Python.

Run with the integrated environment's Python: .venv-all\\Scripts\\python.exe locks\\check_all.py
"""

import importlib
import importlib.metadata as metadata

MODULES = {
    "funground": "funground",
    "funground_solid": "funground-solid",
    "funground_circuits": "funground-circuits",
    "funground_circuits_repath": "funground-circuits-repath",  # circuits' engine
    "funground_physics": "funground-physics",
    "funground_physics.three": "mujoco-core",  # physics in 3D
    "manifold3d": "manifold3d",  # solid's engine
    "box2d": "box2d-python",  # physics in 2D
}

for module, distribution in MODULES.items():
    importlib.import_module(module)
    print(f"{module:28} {distribution} {metadata.version(distribution)}")
print("all loaded")
