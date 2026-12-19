"""funground's core contracts (C1): the code every build shares, internal to the core. Simulation time (``clock``,
ADR-013), shared by every domain that moves on its own: circuits, physics, a learning loop. The honest model
(``honest``, ADR-014): the values, sentences and assumption lines every build tells a learner, and the test they pass. The scene
(``scene``, ADR-012): what solids, physics and circuits show, kept once (import it as ``core_contracts.scene``).

Internal (C1; the clock is ADR-P2, proposed): nothing here is on ``f``, and nothing here imports an engine. A build such as
funground-circuits or funground-physics adds its domains to a ``Clock`` and keeps its own learner-facing controls.
"""
from .clock import CAP_STEPS, STEP, TOLERANCE, Clock
from .honest import ABOUTS, KINDS, LABELS, Assumption, Explanation, Value, numbers_in, untraced

__all__ = ["CAP_STEPS", "STEP", "TOLERANCE", "Clock",
           "ABOUTS", "KINDS", "LABELS", "Assumption", "Explanation", "Value", "numbers_in", "untraced"]
