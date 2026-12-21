#!/usr/bin/env python3
"""Turn a Qualcomm PBL/XBL boot log (from the debug UART) into a stage timeline.

    python3 parse_boot_log.py bootlog.txt            # timeline + where the time went
    python3 parse_boot_log.py bootlog.txt --csv      # CSV for a spreadsheet

XBL log lines look like:  "B -     79574 - SBL1, Start"   (B = time since power-on reset, in µs)
                          "D -     81893 - sbl1_ddr_init"  (D = delta of the step, in µs)
                          "S - Secure Boot: Off"            (S = statistic / information)
Linux lines after XBL (UEFI, kernel) have no such prefix and are ignored here; use
`systemd-analyze` on the board for the Linux part.
"""
import re
import sys

LINE = re.compile(r"^\s*([BDS])\s*-\s*(?:(\d+)\s*-\s*)?(.*?)\s*$")

PHASES = [  # (label, regex on the message) in boot order; used to group the timeline
    ("PBL done (ROM code ran from power-on until here)", r"^PBL, End"),
    ("XBL start (runs from internal SRAM/IMEM)", r"^SBL1, Start"),
    ("Images loaded before DDR is up (SMSS, XBL config, SHRM, CDT)", r"(SMSS|XBL Config|SHRM|CDT) - Image Load, Start"),
    ("DDR init", r"^sbl1_ddr_init, Start"),
    ("DDR training", r"^do_ddr_training|DDR Training"),
    ("Post-DDR images into DDR (DDR, OEM_MISC, AOP, QSEE devcfg, QSEE/TZ, CPUCPFW, QHEE, APPSBL/UEFI)",
     r"(DDR|OEM_MISC|AOP|QSEE Dev Config|QSEE|CPUCPFW|QHEE|APDP|APPSBL) - Image Load, Start"),
    ("XBL end -> QTEE -> hypervisor -> UEFI", r"^SBL1, End"),
]


def parse(path):
    info, events = [], []
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            m = LINE.match(raw)
            if not m:
                continue
            kind, t, msg = m.groups()
            if t is None:
                info.append(msg)                     # "S - Secure Boot: Off" style information
            elif kind in ("B", "S"):                 # "S - 69043 - PBL, End" also carries a time
                events.append((int(t), msg))
    return info, events


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    info, events = parse(sys.argv[1])
    if not events:
        print("No 'B - <time> - <message>' lines found. Is this the XBL part of the UART log?")
        return 1
    if "--csv" in sys.argv:
        print("time_us,time_ms,message")
        for t, msg in events:
            print(f'{t},{t / 1000:.3f},"{msg}"')
        return 0

    print("Board information (S lines):")
    for line in info:
        print(f"  {line}")
    print("\nTimeline (B lines, time since power-on reset):")
    prev = 0
    for t, msg in events:
        print(f"  {t / 1000:9.1f} ms  (+{(t - prev) / 1000:7.1f} ms)  {msg}")
        prev = t

    print("\nPhases:")
    marks = []
    for label, rx in PHASES:
        hit = next((t for t, msg in events if re.search(rx, msg)), None)
        if hit is not None:
            marks.append((hit, label))
    marks.sort()
    end = events[-1][0]
    for i, (t, label) in enumerate(marks):
        nxt = marks[i + 1][0] if i + 1 < len(marks) else end
        print(f"  {t / 1000:9.1f} ms  {label}  [{(nxt - t) / 1000:.1f} ms]")
    print(f"\nTotal until last XBL event: {end / 1000:.1f} ms")
    return 0


if __name__ == "__main__":
    sys.exit(main())
