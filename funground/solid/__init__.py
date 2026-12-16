"""The solid library, as a small stub (ADR-007, ADR-009, D-224).

The code is in the separate package ``funground-solid`` (``funground_solid``), as the models library is in
funground-ml. ``from funground import solid`` brings in its names, or says in one sentence that it is a separate
install. The core never imports manifold3d or numpy.
"""
from __future__ import annotations

try:
    import funground_solid as _library
except ModuleNotFoundError as _error:
    if _error.name != "funground_solid":        # funground_solid is installed but something inside it is missing: say so
        raise
    raise ImportError("The solid library is a separate install: run `python -m pip install funground-solid`") from None

from funground_solid import *  # noqa: F401,F403,E402

__all__ = list(_library.__all__)
