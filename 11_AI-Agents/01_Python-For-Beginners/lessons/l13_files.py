"""Lesson 13 - reading and writing files (text, CSV, JSON)."""
import csv
import json
import tempfile
from pathlib import Path

folder = Path(tempfile.mkdtemp())        # a temporary folder so we don't litter your disk
notes = folder / "notes.txt"

# 'with' closes the file automatically, even if an error happens
with open(notes, "w", encoding="utf-8") as f:
    f.write("first line\n")
    f.write("second line\n")

with open(notes, encoding="utf-8") as f:
    for line_no, line in enumerate(f, start=1):
        print(line_no, line.strip())

notes.write_text("quick write with pathlib\n", encoding="utf-8")   # pathlib shortcut
print(notes.read_text(encoding="utf-8").strip())

# CSV: rows and columns (opens in Excel)
table = folder / "scores.csv"
with open(table, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["name", "score"])
    w.writerows([["Asha", 91], ["Ravi", 78]])
with open(table, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        print(row["name"], int(row["score"]) + 1)

# JSON: dicts and lists as text (used by web APIs and config files)
cfg = {"model": "llama3.2", "temperature": 0.2, "tools": ["search", "read"]}
(folder / "config.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
loaded = json.loads((folder / "config.json").read_text(encoding="utf-8"))
print(loaded["tools"])
print("Files are in", folder)
# EXERCISE: write 5 numbers to numbers.txt (one per line), read them back and print the total.
