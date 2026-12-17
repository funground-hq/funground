"""funground's core contracts (C1): the code every build shares, internal to the core.

- ``clock`` (ADR-P2): simulation time, shared by every domain that moves on its own: circuits, physics, a learning loop.
- ``honest`` (ADR-P3): the honest model: ``Value``, ``Assumption``, ``Explanation``, the closed lists, ``traceable``.
  Import it as ``from funground.core_contracts.honest import ...``.

Internal (C1): nothing here is on ``f``, and nothing here imports an engine. A build such as
funground-circuits or funground-physics adds its domains to a ``Clock`` and keeps its own learner-facing controls.
"""
from .clock import CAP_STEPS, STEP, TOLERANCE, Clock

__all__ = ["CAP_STEPS", "STEP", "TOLERANCE", "Clock"]
