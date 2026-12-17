"""ADR-P3's honest model as one core module (PLT-9): the shared types every build imports.

Ported from the two stand-ins (funground-physics ``funground_physics/honest.py``, funground's
``solid/funground_solid/_honest.py``), whose names and fields it keeps, so each swap is one import.
"""
import dataclasses

import pytest

from funground.core_contracts.honest import (ABOUTS, DEFAULT_SOURCE, KINDS, LABELS, Assumption, Explanation, Value,
                                             assert_traceable, sig, traceable, worst)


def test_labels_abouts_and_kinds_are_closed_lists():
    assert LABELS == ("ideal", "simplified", "typical", "datasheet")
    assert ABOUTS == ("model", "view", "collision", "print")
    assert KINDS == ("result", "diagnostic", "engine failure", "unknown")
    with pytest.raises(ValueError, match="label is one of"):
        Assumption("model", "rough", "text")
    with pytest.raises(ValueError, match="about is one of"):
        Assumption("physics", "ideal", "text")
    with pytest.raises(ValueError, match="kind is one of"):
        Explanation("warning", "text")


def test_the_fields_are_the_stand_ins_fields_so_a_swap_is_one_import():
    def fields(cls):
        return [(f.name, f.default) for f in dataclasses.fields(cls)]
    assert fields(Value) == [("name", dataclasses.MISSING), ("value", dataclasses.MISSING), ("unit", ""),
                             ("source", None), ("si", None)]
    assert fields(Assumption) == [("about", dataclasses.MISSING), ("label", dataclasses.MISSING),
                                  ("text", dataclasses.MISSING), ("values", ()), ("subject", "")]
    assert fields(Explanation) == [("kind", dataclasses.MISSING), ("text", dataclasses.MISSING), ("values", ()),
                                   ("subject", ""), ("step", None), ("status", None)]
    assert DEFAULT_SOURCE == "funground's default"


def test_lines_are_frozen_values_become_a_tuple_and_print_as_their_sentence():
    line = Assumption("collision", "simplified", "collides as 5 boxes", [Value("boxes", 5)], subject="cup")
    assert line.values == (Value("boxes", 5),)
    assert str(line) == "cup: collides as 5 boxes"
    assert str(Assumption("print", "typical", "a 0.4 mm nozzle", [Value("nozzle", 0.4, "mm")])) == "a 0.4 mm nozzle"
    with pytest.raises(dataclasses.FrozenInstanceError):
        line.text = "something else"
    failure = Explanation("engine failure", 'MuJoCo stopped: "mjWARN_BADQACC"', step=12, status="mjWARN_BADQACC")
    assert (failure.step, failure.status) == (12, "mjWARN_BADQACC")


def test_the_worst_label_wins_and_simplified_is_worst():
    assert worst([]) == "ideal"
    assert worst(["ideal", "typical"]) == "typical"
    assert worst(["datasheet", "typical"]) == "typical"
    assert worst(iter(["typical", "simplified", "datasheet"])) == "simplified"
    with pytest.raises(ValueError, match="label is one of"):
        worst(["ideal", "rough"])


def test_numbers_are_shown_to_three_significant_figures():
    assert [sig(x) for x in (0.8, 352.3, 4.1666, 0.024149, 65.43, 1000, 0, -2.345)] == \
        ["0.8", "352", "4.17", "0.0241", "65.4", "1000", "0", "-2.35"]
    assert sig(0.024149, figures=2) == "0.024"


def test_traceable_finds_numbers_no_value_accounts_for():
    good = Assumption("model", "simplified", "a side of radius 20 mm is 64 faces: 0.0241 mm in",
                      [Value("radius", 20, "mm"), Value("sides", 64), Value("gap", 0.024149, "mm")])
    assert traceable(good) == []
    bad = Assumption("model", "simplified", "steps of 1/60 s", [Value("step", 0.0167, "s")])
    assert traceable(bad) == ["1", "60"]


def test_numbers_inside_names_and_quotes_and_with_thousands_are_handled():
    named = Explanation("engine failure", 'MuJoCo stopped (mjWARN_BADQACC) at step 12 on box #3: "error 77"',
                        [Value("step", 12)])
    assert traceable(named) == []
    diagnostic = Explanation("diagnostic", "R1 turns 4.6 W into heat, more than its 250 mW rating",
                             [Value("R1.watts", 4.6, "W"), Value("R1.rating", 250, "mW")])
    assert traceable(diagnostic) == []
    big = Explanation("result", "it took 10,000 steps", [Value("steps", 10000)])
    assert traceable(big) == []


def test_assert_traceable_names_each_line_with_an_untraced_number():
    good = Explanation("result", "65.4 g", [Value("mass", 65.43, "g")])
    assert_traceable([good])
    assert_traceable([])
    bad = Explanation("result", "65.4 g in 3 parts", [Value("mass", 65.43, "g")], subject="cup")
    with pytest.raises(AssertionError, match=r"cup: 65.4 g in 3 parts -> \['3'\]"):
        assert_traceable([good, bad])


def test_the_module_is_not_on_f_and_imports_only_the_standard_library():
    import funground as f
    for name in ("Value", "Assumption", "Explanation", "traceable"):
        assert not hasattr(f, name)
    import funground.core_contracts.honest as module
    source = open(module.__file__, encoding="utf-8").read()
    imports = [line for line in source.splitlines() if line.startswith(("import ", "from "))]
    assert imports == ["from __future__ import annotations", "import math", "import re",
                       "from dataclasses import dataclass"]
