#!/usr/bin/env python3
"""List what a Qualcomm flat_build will write, before you flash it.

    python3 list_rawprogram.py flat_build/spinor/dragon-q6a/rawprogram0.xml

Prints every <program> entry (partition label, file, start sector, size), says which boot
stage each file is, checks that the file exists next to the XML, prints its SHA-256 (keep it
as your record of exactly what you flashed) and warns about dangerous entries (secdata = fuses).
"""
import hashlib
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROLE = {  # partition label (upper case) -> what it is
    "XBL": "XBL: eXtensible Boot Loader (loaded by PBL into internal SRAM, inits DDR)",
    "XBL_CONFIG": "XBL config: board/PMIC/clock settings for XBL",
    "XBLRAMDUMP": "XBL RAM-dump handler",
    "SHRM": "SHRM: DDR / shared-resource manager firmware",
    "AOP": "AOP: always-on processor (power/clock management)",
    "TZ": "QTEE / TrustZone (tz.mbn)",
    "DEVCFG": "QTEE device configuration",
    "HYP": "Qualcomm hypervisor (hypvm.mbn)",
    "CPUCP": "CPUCP: CPU control processor firmware (DVFS)",
    "QUP": "QUP v3 serial-engine firmware (UART/SPI/I2C)",
    "UEFI": "UEFI (EDK II) = APPSBL",
    "IMAGEFV": "UEFI firmware volume (extra UEFI drivers / config)",
    "DDR": "DDR training data (written by XBL, erasable to force retraining)",
    "APDP": "Debug policy image",
    "VARSTORE": "UEFI variable store (boot entries, secure-boot keys)",
    "SMBIOS": "SMBIOS tables (board identity for the OS)",
    "PLAT": "Platform FAT12 partition (UEFI platform data)",
    "PRIMARYGPT": "Partition table (GPT)",
    "BACKUPGPT": "Partition table backup (GPT)",
}
DANGER = {"SECDATA": "FUSE BLOWING: sec.elf here blows QFPROM fuses on next boot (irreversible)"}


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    xml = Path(sys.argv[1])
    root = ET.parse(xml).getroot()
    sector = int(root.find("program").get("SECTOR_SIZE_IN_BYTES", "512")) if root.find("program") is not None else 512
    print(f"{'label':<14}{'file':<22}{'start':>10}{'size KiB':>10}  role / check")
    warnings = 0
    for p in root.iter("program"):
        label = p.get("label", "")
        fname = p.get("filename", "")
        start = p.get("start_sector", "?")
        size_kib = int(p.get("num_partition_sectors", "0")) * sector // 1024
        role = ROLE.get(label.upper(), "")
        note = ""
        if label.upper() in DANGER and fname:
            note = "!! " + DANGER[label.upper()]
            warnings += 1
        elif fname:
            f = xml.parent / fname
            note = ("sha256 " + hashlib.sha256(f.read_bytes()).hexdigest()[:16] + "…") if f.is_file() else "file missing (entry skipped by the tool)"
        print(f"{label:<14}{fname or '-':<22}{start:>10}{size_kib:>10}  {role}{'  | ' + note if note else ''}")
    if warnings:
        print(f"\n{warnings} DANGEROUS entr{'y' if warnings == 1 else 'ies'}: do not flash this XML unless you mean it.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
