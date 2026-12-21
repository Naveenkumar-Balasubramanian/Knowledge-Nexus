"""Checks that every lesson runs without an error:  python -m pytest -q"""
import subprocess
import sys
from pathlib import Path

import pytest

LESSONS = sorted((Path(__file__).resolve().parent.parent / "lessons").glob("l*.py"))


@pytest.mark.parametrize("lesson", LESSONS, ids=[p.stem for p in LESSONS])
def test_lesson_runs(lesson):
    if lesson.stem.startswith("l22"):
        pytest.importorskip("numpy")
    r = subprocess.run([sys.executable, str(lesson)], stdin=subprocess.DEVNULL,
                       capture_output=True, text=True, timeout=60, cwd=lesson.parent)
    assert r.returncode == 0, r.stderr
