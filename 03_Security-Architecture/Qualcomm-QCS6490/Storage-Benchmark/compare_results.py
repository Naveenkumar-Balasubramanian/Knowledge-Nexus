#!/usr/bin/env python3
"""Compare storage_bench.sh results:  python3 compare_results.py [results.csv]

Prints one Markdown table per test (latest run per label) with each medium relative to
the slowest one, ready to paste into README.md."""
import csv
import sys
from collections import OrderedDict

rows = list(csv.DictReader(open(sys.argv[1] if len(sys.argv) > 1 else "results.csv")))
latest = OrderedDict()
for r in rows:                                   # keep the last run per (label, test)
    latest[(r["label"], r["test"])] = r
tests = OrderedDict((r["test"], None) for r in rows)
for test in tests:
    sel = [r for (lab, t), r in latest.items() if t == test]
    if not sel:
        continue
    key = "MBps" if test.startswith("seq") else "IOPS"
    base = min(float(r[key]) for r in sel) or 1.0
    print(f"\n### {test}\n\n| Medium | Link | MB/s | IOPS | p99 latency (µs) | vs slowest |\n|---|---|---|---|---|---|")
    for r in sorted(sel, key=lambda r: -float(r[key])):
        print(f"| {r['label']} ({r['device']}, {r['fs']}) | {r['link'] or '?'} | {r['MBps']} | {r['IOPS']} | {r['p99_us']} | {float(r[key]) / base:.1f}x |")
