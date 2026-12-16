"""Record a short wire stream of a known 3D scene for the viewer check: python tools/record_stream.py [OUT.json].

The stream is the messages of a few frames (meshes once, then frames) plus "expect": where each test body is and
what colour it is, so web/viewer_check.html can look at the pixels under it. Runs without FunGround.
"""
import json
import sys
from pathlib import Path

from funground_physics import three

out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / "web" / "check" / "stream.json")
world = three.World()
world.ground(size=8)
bodies = {
    "red box": world.box((-1.2, 0, 0.4), (0.8, 0.8, 0.8), color=(220, 30, 30)),
    "blue ball": world.ball((1.2, 0, 0.4), 0.8, color=(30, 60, 230)),
    "green capsule": world.capsule((-0.6, 1.6, 0.3), (0.6, 1.6, 0.3), 0.5, color=(30, 170, 60)),
}
bodies["blue ball"].outline = True
world.view.look((0, -6, 3.5), (0, 0.4, 0.3))
sender = three.WireSender()
messages = []
for _ in range(10):
    world.update(1 / 60)
    messages += sender.messages(world)
expect = [{"name": name, "id": body.id, "position": list(body.position),
           "color": [c / 255 for c in rgb]}
          for (name, body), rgb in zip(bodies.items(), [(220, 30, 30), (30, 60, 230), (30, 170, 60)])]
out.write_text(json.dumps({"messages": messages, "expect": expect}) + "\n")
print(f"{out}: {len(messages)} messages, {out.stat().st_size} bytes")
