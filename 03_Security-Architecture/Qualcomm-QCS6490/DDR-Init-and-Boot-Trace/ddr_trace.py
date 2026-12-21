#!/usr/bin/env python3
"""Pull the DDR bring-up out of a Qualcomm PBL/XBL UART log and explain it step by step.

    python3 ddr_trace.py bootlog.txt                 # DDR card + step timeline + verdict
    python3 ddr_trace.py first.txt later.txt         # compare two boots (e.g. full training vs restore)
    python3 ddr_trace.py bootlog.txt --csv           # DDR events as CSV

Log lines look like  "B -  814746 - sbl1_ddr_init, Start"  (B = µs since power-on reset)
                     "D -   81893 - sbl1_ddr_init"         (D = how long that step took, µs)
                     "S - Boot Interface: SPI"              (S = information)
Only standard library. Works on any Qualcomm XBL log that uses these line names.
"""
import re
import sys

LINE = re.compile(r"^\s*([BDS])\s*-\s*(?:(\d+)\s*-\s*)?(.*?)\s*$")

# JEDEC LPDDR manufacturer IDs (mode register MR5), as listed in Linux drivers/memory/jedec_ddr.h
MANUFACTURER = {1: "Samsung", 2: "Qimonda", 3: "Elpida", 4: "Etron", 5: "Nanya", 6: "SK hynix", 7: "Mosel",
                8: "Winbond", 9: "ESMT", 11: "Spansion", 12: "SST", 13: "ZMOS", 14: "Intel",
                254: "Numonyx", 255: "Micron"}

# (pattern, plain-English meaning) in boot order. First match wins.
STEPS = [
    (r"^DTB\s+Found: \[pre-ddr\]", "XBL found its pre-DDR device tree (board settings it needs before RAM works)"),
    (r"^sbl1_hw_platform_pre_ddr", "Platform detection before DDR (which board/SoC variant)"),
    (r"^SHRM\s*-\s*Image Load", "Load SHRM firmware: the DDR subsystem's own controller (runs frequency switches later)"),
    (r"^boot_cdt_init|^CDT\s*-\s*Image Load", "Load the CDT (configuration data table): board ID and DDR parameters"),
    (r"^CDT Version", "CDT identifies the platform"),
    (r"^sbl1_hw_pre_ddr_init", "Hardware set-up before DDR: clocks, PMIC power rails for the DRAM and PHY"),
    (r"^sbl1_load_ddr_training_data", "Read saved training results from the 'ddr' partition (if any)"),
    (r"^Pre_DDR_clock_init", "Start the DDR clocks at a safe low frequency"),
    (r"^sbl1_ddr_set_params", "Program controller + PHY with the timing parameters from CDT/XBL config"),
    (r"^sbl1_ddr_init, Start", "DDR init starts: power-up sequence, reset, ZQ calibration, mode registers"),
    (r"DDR detected", "DRAM answered: the memory type was identified"),
    (r"^eCDT MRR", "Mode registers read (MRR) from the DRAM into the extended CDT"),
    (r"^DSF version", "Version of DSF, Qualcomm's DDR System Firmware inside XBL"),
    (r"^Manufacturer ID", "DRAM vendor and device type read from mode registers"),
    (r"^Rank \d+ size", "Density per rank (chip select) read from mode registers"),
    (r"^Row Ham", "Row Hammer capability check per channel and rank"),
    (r"^sbl1_ddr_init", "DDR init finished"),
    (r"^do_ddr_training, Start", "Training starts"),
    (r"Training Restore", "Training RESTORE: saved results reused, no full training"),
    (r"Start of DDR Training$|DDR Training, Start|Full DDR Training", "FULL training: every step measured again"),
    (r"^Current DDR Freq", "Frequency DDR runs at when XBL continues"),
    (r"^Max enabled DDR Freq", "Highest frequency enabled for this board"),
    (r"^DDR Frequency", "Operating frequency set"),
    (r"^do_ddr_training|^sbl1_do_ddr_training", "Training finished"),
    (r"^DDR\s*-\s*Image Load", "First image loaded INTO DDR: RAM works from here on"),
    (r"^DTB\s+Found: \[post-ddr\]", "Post-DDR device tree found"),
    (r"^sbl1_post_ddr_init", "Set-up after DDR (now XBL can use RAM)"),
    (r"^DDR_ABORT", "DDR FAILED: XBL stopped bringing up the memory"),
    (r"^Error code", "XBL error handler"),
    (r"sbl_error_handler|boot_error_handler", "XBL error handler"),
]

ABORT_FIELDS = {
    "REASON": "what went wrong",
    "FREQ": "frequency at which it failed",
    "CHANNEL": "DDR channel (QCS6490: 2 channels x 16 bit)",
    "CHIPSELECT": "rank (CS0/CS1)",
    "BYTE": "byte lane",
    "BIT": "data bit inside the byte lane",
    "LIMIT": "pass limit of the test",
    "VALUE": "measured value",
}


def parse(path):
    """Return list of (kind, time_us or None, message) for B/D/S lines."""
    out = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for raw in f:
            if raw.lstrip().startswith("#"):
                continue
            m = LINE.match(raw)
            if m:
                kind, t, msg = m.groups()
                out.append((kind, int(t) if t else None, msg))
    return out


def meaning(msg):
    for pat, text in STEPS:
        if re.search(pat, msg):
            return text
    return None


def summarize(lines):
    s = {"type": None, "manufacturer": None, "device_type": None, "ranks": {}, "dsf": None,
         "cur_mhz": None, "max_mhz": None, "mode": "unknown", "abort": None, "errors": [],
         "rowhammer": 0, "init_us": None, "train_us": None, "init_start": None, "ddr_ready": None}
    for kind, t, msg in lines:
        if m := re.search(r"(LP\d\w?) DDR detected", msg):
            s["type"] = m.group(1)
        if m := re.search(r"Manufacturer ID = (\d+), Device Type = (\d+)", msg):
            s["manufacturer"], s["device_type"] = int(m.group(1)), int(m.group(2))
        for r, mb in re.findall(r"Rank (\d+) size = (\d+) MB", msg):
            s["ranks"][int(r)] = int(mb)
        if m := re.search(r"DSF version = ([\d.]+)", msg):
            s["dsf"] = m.group(1)
        if m := re.search(r"Current DDR Freq = (\d+)", msg):
            s["cur_mhz"] = int(m.group(1))
        if m := re.search(r"Max enabled DDR Freq = (\d+)", msg):
            s["max_mhz"] = int(m.group(1))
        if "Training Restore" in msg:
            s["mode"] = "restore"
        elif re.search(r"Start of DDR Training$|Full DDR Training|DDR Training, Start", msg) and s["mode"] != "restore":
            s["mode"] = "full"
        if msg.startswith("Row Hammer Check"):
            s["rowhammer"] += 1
        if msg.startswith("DDR_ABORT"):
            s["abort"] = dict(re.findall(r"(\w+)=([^,\s]+)", msg))
        if msg.startswith("Error code") or "error_handler" in msg:
            s["errors"].append(msg)
        if kind == "D" and re.match(r"sbl1_ddr_init$", msg):
            s["init_us"] = t
        if kind == "D" and re.match(r"(do_ddr_training, Delta|do_ddr_training$)", msg):
            s["train_us"] = t
        if kind == "B" and msg.startswith("sbl1_ddr_init, Start"):
            s["init_start"] = t
        if kind == "B" and re.match(r"DDR\s*-\s*Image Load", msg):
            s["ddr_ready"] = t
    return s


def card(s):
    ms = lambda us: f"{us / 1000:.1f} ms" if us is not None else "-"
    vendor = MANUFACTURER.get(s["manufacturer"], "unknown") if s["manufacturer"] is not None else "-"
    total = sum(s["ranks"].values())
    rows = [
        ("DRAM type", s["type"] or "-"),
        ("Vendor (MR5)", f"{s['manufacturer']} = {vendor}" if s["manufacturer"] is not None else "-"),
        ("Device type", s["device_type"] if s["device_type"] is not None else "-"),
        ("Ranks", ", ".join(f"rank {r}: {mb} MB" for r, mb in sorted(s["ranks"].items())) or "-"),
        ("Total", f"{total} MB" if total else "-"),
        ("DSF version", s["dsf"] or "-"),
        ("Frequency", f"{s['cur_mhz'] or '-'} MHz now, {s['max_mhz'] or '-'} MHz max enabled"),
        ("Training", {"restore": "RESTORE (saved data reused)", "full": "FULL (trained from scratch)"}.get(s["mode"], "not seen")),
        ("Row Hammer checks", s["rowhammer"] or "-"),
        ("DDR init took", ms(s["init_us"])),
        ("Training took", ms(s["train_us"])),
        ("Power-on -> DDR usable", ms(s["ddr_ready"])),
    ]
    w = max(len(k) for k, _ in rows)
    return "\n".join(f"  {k:<{w}}  {v}" for k, v in rows)


def report(path):
    lines = parse(path)
    if not lines:
        print(f"{path}: no 'B/D/S - <µs> - <message>' lines. Is this the XBL part of the UART log?")
        return None
    s = summarize(lines)
    print(f"=== {path}\n\nDDR card:\n{card(s)}\n\nSteps (B = time since power-on, D = duration of the step):")
    for kind, t, msg in lines:
        text = meaning(msg)
        if text is None:
            continue
        stamp = f"{t / 1000:9.1f} ms" if t is not None else " " * 12
        tag = "took" if kind == "D" else "at  "
        short = msg if len(msg) <= 60 else msg[:57] + "..."
        print(f"  {kind} {tag} {stamp}  {short:<60}  <- {text}")
    print("\nVerdict:")
    if s["abort"]:
        a = s["abort"]
        print(f"  DDR bring-up FAILED: {a.get('REASON', '?')}")
        for k, v in a.items():
            note = ABORT_FIELDS.get(k, "")
            print(f"    {k:<10} = {v:<28} {note}{' (DC = not applicable / dont care)' if v == 'DC' else ''}")
        for e in s["errors"]:
            print(f"    {e}")
        print("  Next steps: see 'When it fails' in README.md (power supply, re-flash SPI firmware, erase 'ddr', RMA).")
    elif s["ddr_ready"]:
        print(f"  DDR is up; XBL starts loading images into DDR at {s['ddr_ready'] / 1000:.1f} ms.")
    else:
        print("  No DDR result in this log (cut off before DDR, or different log format).")
    return s


def compare(a, b):
    print("\n=== Compare")
    keys = [("mode", "training mode"), ("train_us", "training time (µs)"), ("init_us", "init time (µs)"),
            ("ddr_ready", "power-on -> DDR usable (µs)"), ("cur_mhz", "current MHz")]
    for k, label in keys:
        print(f"  {label:<30} {str(a[k]):>12} {str(b[k]):>12}")
    if a["train_us"] and b["train_us"]:
        print(f"  Training difference: {(a['train_us'] - b['train_us']) / 1000:+.1f} ms (first minus second)")


def main(argv):
    files = [x for x in argv if not x.startswith("--")]
    if not files:
        print(__doc__)
        return 2
    if "--csv" in argv:
        print("kind,time_us,message,meaning")
        for kind, t, msg in parse(files[0]):
            if meaning(msg):
                print(f'{kind},{t if t is not None else ""},"{msg}","{meaning(msg)}"')
        return 0
    results = [report(f) for f in files]
    if len(results) == 2 and all(results):
        compare(*results)
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
