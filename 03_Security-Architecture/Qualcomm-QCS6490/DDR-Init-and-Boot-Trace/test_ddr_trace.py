"""Run: python3 -m pytest -q test_ddr_trace.py"""
from pathlib import Path

import ddr_trace as t

HERE = Path(__file__).parent


def test_restore_sample_card():
    s = t.summarize(t.parse(HERE / "sample_ddr_restore.txt"))
    assert s["type"] == "LP4" and s["mode"] == "restore"
    assert s["ranks"] == {0: 2048, 1: 4096} and s["manufacturer"] == 1
    assert (s["cur_mhz"], s["max_mhz"]) == (1709, 2092)
    assert s["train_us"] == 51057 and s["ddr_ready"] == 996252 and s["rowhammer"] == 4


def test_abort_sample_decoded():
    s = t.summarize(t.parse(HERE / "sample_ddr_abort.txt"))
    assert s["type"] == "LP5" and s["ddr_ready"] is None
    assert s["abort"]["REASON"] == "NO_MEMORY_DEVICE_DETECTED" and s["abort"]["CHANNEL"] == "0"


def test_full_training_line_detected(tmp_path):
    log = tmp_path / "full.txt"
    log.write_text("B - 900000 - do_ddr_training, Start\nB - 910000 - DDR: Start of DDR Training\n"
                   "D - 400000 - do_ddr_training, Delta\n")
    s = t.summarize(t.parse(log))
    assert s["mode"] == "full" and s["train_us"] == 400000
