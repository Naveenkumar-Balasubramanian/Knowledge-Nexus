#!/usr/bin/env python3
"""Regenerate CRA-Checklist.csv from the checklist in 03-Checklist.md (run after editing it)."""
import csv
import re
from pathlib import Path

here = Path(__file__).resolve().parent
section = ""
rows = []
for line in (here / "03-Checklist.md").read_text(encoding="utf-8").splitlines():
    h = re.match(r"^## (\d+)\. (.+)", line)
    if h:
        section = f"{h.group(1)} {h.group(2)}".replace("**", "")
    sub = re.match(r"^  - (.+)", line)
    if sub and rows and rows[-1][1] == section:
        rows[-1][2] += " " + re.sub(r"\*\*|`|\*", "", sub.group(1)).strip()
        r = re.search(r"\*([^*]+)\*\s*$", sub.group(1))
        if r:
            rows[-1][3] = r.group(1)
            rows[-1][2] = rows[-1][2].replace(r.group(1), "").strip()
        continue
    m = re.match(r"^- \[ \] \*\*(\d+\.\d+)(?: ([^*]+))?\*\*\.?\s*(.*)", line)
    if m:
        item_id, title, text = m.group(1), (m.group(2) or "").strip(), m.group(3)
        ref = ""
        r = re.search(r"\*([^*]+)\*\s*$", text)
        if r:
            ref, text = r.group(1), text[: r.start()].strip()
        text = re.sub(r"\*\*|`", "", text)
        req = f"{title}: {text}" if title else text
        rows.append([item_id, section, req.strip(), ref, "", "Not started", "", ""])

with open(here / "CRA-Checklist.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["ID", "Section", "Requirement / task", "CRA reference", "Owner", "Status", "Due date", "Evidence (link)"])
    w.writerows(rows)
print(f"wrote {len(rows)} items")
