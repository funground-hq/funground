"""funground's simulation time, shared by every domain that moves on its own: circuits, physics, a learning loop.

Internal (ADR-P2, proposed): nothing here is on ``f``, and nothing here imports an engine. A build such as
funground-circuits or funground-physics adds its domains to a ``Clock`` and keeps its own learner-facing controls.
"""
from .clock import CAP_STEPS, STEP, TOLERANCE, Clock

__all__ = ["CAP_STEPS", "STEP", "TOLERANCE", "Clock"]
