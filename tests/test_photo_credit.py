"""The cricketer's photograph is credited wherever funground names it or shows it (S-433).

The photo is CC BY-SA 3.0, by "Sampath s at the English Wikipedia" (its Commons file page asks for that credit). Every
file in the repository that names the data file must name its author too, and every gallery picture made from it
carries the credit line under it.
"""
from __future__ import annotations

import subprocess

from conftest import ROOT

PHOTO = "kumar_sangakkara_640.jpg"
AUTHOR = "Sampath s at the English Wikipedia"
TEXT = {".md", ".py", ".txt", ".toml", ".json", ".html", ".js"}


def _tracked():
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [ROOT / name for name in out.splitlines() if (ROOT / name).suffix in TEXT]


def test_every_file_that_names_the_photo_names_its_author():
    missing = [p.relative_to(ROOT).as_posix() for p in _tracked()
               if p.is_file() and p.name != "test_photo_credit.py"
               and PHOTO in (text := p.read_text(encoding="utf-8", errors="replace")) and AUTHOR not in text]
    assert missing == []


def test_each_gallery_picture_of_the_photo_has_its_credit_line_under_it():
    index = (ROOT / "docs" / "gallery" / "README.md").read_text(encoding="utf-8")
    for picture in ("images/models-01_stick_figure.png", "images/models-06_teach_by_example.png"):
        section = index.split(picture, 1)[1].split("\n### ", 1)[0]
        assert f"*Photo: {AUTHOR}, Wikimedia Commons" in section, picture
        assert "CC BY-SA 3.0" in section
