"""ADR-014 (ADR-P3): the honest model in core (PLT-9). Its closed lists, its three types, the traceability test every
capability runs, and that the builds' stand-ins can be swapped for it."""
from __future__ import annotations

import dataclasses
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

from funground.core_contracts import honest
from funground.core_contracts.honest import (ABOUTS, KINDS, LABELS, Assumption, Explanation, Value, numbers_in,
                                             untraced)

ROOT = Path(__file__).resolve().parents[1]


# --- the closed lists (§§ 1-3) -------------------------------------------------------------------------------------

def test_the_three_lists_are_closed_and_as_the_adr_writes_them():
    assert LABELS == ("ideal", "simplified", "typical", "datasheet")
    assert KINDS == ("result", "diagnostic", "engine failure", "unknown")
    assert ABOUTS == ("model", "view", "collision", "print")
    assert all(isinstance(t, tuple) for t in (LABELS, KINDS, ABOUTS))      # nobody appends to a tuple


def test_a_word_outside_a_list_is_refused():
    with pytest.raises(ValueError, match="about is one of"):
        Assumption("printer", "simplified", "text")
    with pytest.raises(ValueError, match="label is one of"):
        Assumption("model", "rough", "text")
    with pytest.raises(ValueError, match="kind is one of"):
        Explanation("warning", "text")


# --- the three types -------------------------------------------------------------------------------------------------

def test_a_line_prints_as_its_sentence_with_its_subject():
    line = Assumption("collision", "simplified", "collides as 5 convex pieces", [Value("pieces", 5)], subject="cup")
    assert str(line) == "cup: collides as 5 convex pieces"
    assert str(Explanation("result", "D9 is at 5 V.")) == "D9 is at 5 V."


def test_values_are_kept_as_a_tuple_and_everything_is_frozen():
    line = Assumption("model", "ideal", "a box", [Value("width", 20, "mm")])
    assert line.values == (Value("width", 20, "mm"),)
    with pytest.raises(dataclasses.FrozenInstanceError):
        line.text = "changed"
    with pytest.raises(dataclasses.FrozenInstanceError):
        Value("a", 1).value = 2


def test_a_value_carries_si_for_tools_and_a_source_for_a_limit():
    v = Value("height", 40, "mm", source="funground's default", si=0.04)
    assert (v.unit, v.source, v.si) == ("mm", "funground's default", 0.04)


def test_an_engine_failure_carries_the_engine_s_status_and_the_step():
    e = Explanation("engine failure", "the engine could not keep the joints together at step 212",
                    [Value("step", 212)], subject="world", step=212, status="mjWARN_BADQACC")
    assert (e.step, e.status) == (212, "mjWARN_BADQACC")


# --- the builds can swap their stand-ins for core's ------------------------------------------------------------------

def _fields(cls):
    return [(f.name, f.default) for f in dataclasses.fields(cls)]


def _solids_stand_in():
    path = ROOT / "solid" / "funground_solid" / "_honest.py"
    spec = importlib.util.spec_from_file_location("solids_honest_stand_in", path)
    module = importlib.util.module_from_spec(spec)
    import sys
    sys.modules[spec.name] = module                     # dataclasses look their module up while being made
    spec.loader.exec_module(module)
    return module


def test_core_has_solids_stand_in_s_names_fields_order_and_defaults():
    solids = _solids_stand_in()
    for name in ("Value", "Assumption", "Explanation"):
        assert _fields(getattr(honest, name)) == _fields(getattr(solids, name)), name
    for name in ("LABELS", "ABOUTS", "KINDS"):
        assert getattr(honest, name) == getattr(solids, name), name


def test_core_has_the_fields_physics_added_in_adr_014():
    # ADR-014's status line: accepted "with physics' two extra honest fields (subject; Explanation.step and .status)"
    assert "subject" in dict(_fields(Assumption)) and "subject" in dict(_fields(Explanation))
    assert dict(_fields(Explanation))["step"] is None and dict(_fields(Explanation))["status"] is None


def test_positional_arguments_mean_what_they_mean_in_the_stand_ins():
    # solids' tests build lines positionally: Assumption(about, label, text)
    line = Assumption("model", "simplified", "64 flat faces")
    assert (line.about, line.label, line.text) == ("model", "simplified", "64 flat faces")
    e = Explanation("unknown", "overhangs are not checked")
    assert (e.kind, e.text) == ("unknown", "overhangs are not checked")


# --- the test every capability runs (§ 4) ---------------------------------------------------------------------------

def test_the_adr_s_own_examples_are_traced():
    line = Assumption("model", "simplified",
                      "a round side of radius 20 mm is 64 flat faces: at most 0.0241 mm inside the circle",
                      [Value("radius", 20, "mm"), Value("sides", 64, ""), Value("gap", 0.0241, "mm")])
    assert untraced(line) == []
    e = Explanation("diagnostic", "R1 turns 4.6 W into heat, more than its 0.25 W rating (a common 1/4 W resistor).",
                    [Value("R1.watts", 4.6, "W"),
                     Value("R1.rating.max_power", 0.25, "W", source="a common 1/4 W resistor")], subject="R1")
    assert untraced(e) == []


def test_a_number_with_no_value_behind_it_is_caught():
    e = Explanation("result", "The LED carries 12.2 mA at 2.01 V.", [Value("LED1.amps", 12.2, "mA")])
    assert untraced(e) == ["2.01"]


def test_a_value_traces_a_number_rounded_as_the_text_shows_it():
    assert untraced(Explanation("result", "The cup weighs 65.4 g.", [Value("mass", 65.43, "g")])) == []
    assert untraced(Explanation("result", "The cup weighs 65 g.", [Value("mass", 65.43, "g")])) == []
    assert untraced(Explanation("result", "The cup weighs 65.5 g.", [Value("mass", 65.43, "g")])) == ["65.5"]


def test_names_and_citations_are_not_numbers_to_trace():
    # R1, A0, D13 and 3D are names; a number in the subject or a value's source is a citation
    e = Explanation("result", "R1 on A0 and D13 prints in 3D at 5 V.", [Value("volts", 5, "V")], subject="R1")
    assert untraced(e) == []


def test_a_number_after_a_hash_is_a_name():
    # from physics' tests: "box #47" names a body; it is not a quantity
    e = Explanation("result", "box #47 falls 2.5 m.", [Value("drop", 2.5, "m")], subject="box #47")
    assert untraced(e) == []
    assert numbers_in("box #47 and #3, 12 kg") == ["12"]


def test_an_engine_s_quoted_words_are_not_claims():
    # from physics' tests: an engine failure quotes the engine (ADR-014 § 2); its numbers are its own words
    e = Explanation("engine failure", 'The engine refused the shape at step 3: "at least 4 vertices required ... id 0".',
                    [Value("step", 3)], step=3, status="mjERR")
    assert untraced(e) == []
    unquoted = Explanation("engine failure", "The engine refused the shape: at least 4 vertices required.")
    assert untraced(unquoted) == ["4"]                                 # outside quotes it is a claim, and untraced
    assert untraced(Explanation("result", "“id 9” moved 2 m.", [Value("d", 2, "m")])) == []


def test_numbers_are_read_as_written():
    assert numbers_in("1,000 ohms, -3 dB, −2 °C, 2.50 V, 1/4 W, R1, 3D") == ["1,000", "-3", "-2", "2.50", "1", "4"]


def test_any_object_with_text_and_values_can_be_checked():
    stand_in = SimpleNamespace(text="moves 12 cm in a step", values=[SimpleNamespace(value=12, source=None)])
    assert untraced(stand_in) == []


# --- where it lives (§ 5) ---------------------------------------------------------------------------------------------

def test_it_is_not_on_f_and_imports_no_engine():
    import funground as f
    for name in ("Value", "Explanation", "Assumption", "untraced"):
        assert not hasattr(f, name), name
    source = Path(honest.__file__).read_text(encoding="utf-8")
    imports = [line for line in source.splitlines() if line.startswith(("import ", "from "))]
    assert imports == ["from __future__ import annotations", "import re", "from dataclasses import dataclass"]
