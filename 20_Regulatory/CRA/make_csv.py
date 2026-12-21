#!/usr/bin/env python3
"""Regenerate the CSV trackers from the pages:
  CRA-Checklist.csv                 <- 03-Checklist.md
  BU-Assessment-Questions.csv       <- 05-Business-Unit-Assessment.md
  CRA-Requirements-Expectations.csv <- 06-Requirements-and-Expectations.md
Run after editing any of them."""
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


# --- Business-unit assessment questions (05-Business-Unit-Assessment.md) ---
section = ""
qrows = []
for line in (here / "05-Business-Unit-Assessment.md").read_text(encoding="utf-8").splitlines():
    h = re.match(r"^## (Phase \d+: .+)", line)
    if h:
        section = h.group(1)
    m = re.match(r"^- \[ \] \*\*(Q\d+\.\d+)\*\* (.+?)(?: \*\(([^)]*)\)\*)?$", line)
    if m:
        qrows.append([m.group(1), section, re.sub(r"\*\*|`", "", m.group(2)).strip(), m.group(3) or "", "", "", "Open"])
with open(here / "BU-Assessment-Questions.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["ID", "Phase", "Question", "Ask", "Answer", "Evidence (link)", "Status"])
    w.writerows(qrows)
print(f"wrote {len(qrows)} BU questions")


# --- Requirements and expectations (06-Requirements-and-Expectations.md) ---
group = ""
rrows = []
for line in (here / "06-Requirements-and-Expectations.md").read_text(encoding="utf-8").splitlines():
    h = re.match(r"^## ([A-J])\. (.+)", line)
    if h:
        group = f"{h.group(1)}. {h.group(2)}"
    if re.match(r"^\| R\d+ \|", line):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        cells = [re.sub(r"\*\*|`", "", c) for c in cells]
        if group.startswith("H."):
            rid, ref, cls, routes, exp = cells[:5]
            req, chk = f"{cls}: {routes}", "8.1"
        elif group.startswith("J."):
            rid, ref, breach, fine = cells[:4]
            req, exp, chk = breach, f"Maximum fine: {fine}", ""
        else:
            rid, ref, req, exp, chk = (cells + [""] * 5)[:5]
        rrows.append([rid, group, ref, req, exp, chk, "", "Not started", ""])
with open(here / "CRA-Requirements-Expectations.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["ID", "Group", "CRA reference", "Requirement (paraphrased)", "Expectation (evidence)",
                "Checklist item", "Owner", "Status", "Evidence (link)"])
    w.writerows(rrows)
print(f"wrote {len(rrows)} requirement rows")
