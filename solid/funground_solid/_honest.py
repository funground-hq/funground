"""The honest model's lines (ADR-014, PLT-9): core's module, used by every part of the solid library.

This file held a stand-in until core's module existed. Core's ``funground/core_contracts/honest.py`` (funground #54)
has the same names, fields and defaults (its test checks so), so the solid library now imports it from there and
keeps this module's name, so nothing else in the library changes. ``untraced`` is core's test that every number in a
sentence comes from one of its values.
"""
from funground.core_contracts.honest import (ABOUTS, KINDS, LABELS, Assumption, Explanation, Value,  # noqa: F401
                                             untraced)
