"""Lesson 23 - mini project: a CAN log analyser that uses everything you learned.

It generates a fake CAN log, saves it to CSV, reads it back, finds suspicious IDs
and prints a report with a text bar chart.
"""
import csv
import random
import tempfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Frame:
    time_ms: int
    can_id: int
    data: str


def make_log(n=200, seed=7):
    random.seed(seed)
    normal_ids = [0x100, 0x120, 0x200, 0x2F0]
    frames = []
    for t in range(n):
        can_id = random.choice(normal_ids)
        if 120 <= t < 160:                     # an "attack": flooding with ID 0x000
            can_id = 0x000
        frames.append(Frame(t * 10, can_id, f"{random.randrange(256):02X}"))
    return frames


def save(frames, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["time_ms", "can_id", "data"])
        for fr in frames:
            w.writerow([fr.time_ms, hex(fr.can_id), fr.data])


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [Frame(int(r["time_ms"]), int(r["can_id"], 16), r["data"]) for r in csv.DictReader(f)]


def report(frames, known_ids):
    counts = Counter(fr.can_id for fr in frames)
    print(f"{len(frames)} frames, {len(counts)} distinct IDs\n")
    biggest = max(counts.values())
    for can_id, c in counts.most_common():
        bar = "#" * round(40 * c / biggest)
        flag = "" if can_id in known_ids else "  <-- UNKNOWN ID"
        print(f"{can_id:#05x} {c:4d} {bar}{flag}")
    suspicious = [i for i in counts if i not in known_ids]
    return suspicious


if __name__ == "__main__":
    path = Path(tempfile.mkdtemp()) / "can_log.csv"
    save(make_log(), path)
    frames = load(path)
    bad = report(frames, known_ids={0x100, 0x120, 0x200, 0x2F0})
    print("\nSuspicious IDs:", [hex(i) for i in bad])
# EXERCISES: 1) also flag IDs whose frame rate doubles in any 100 ms window;
# 2) draw the bar chart with matplotlib (pip install matplotlib) and save it as a PNG.
