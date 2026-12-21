#!/usr/bin/env python3
"""Read one fio --output-format=json result on stdin, print 'MB/s,IOPS,p99_us'."""
import json
import sys

job = json.load(sys.stdin)["jobs"][0]
side = "read" if job["read"]["io_bytes"] else "write"
d = job[side]
p99 = d.get("clat_ns", {}).get("percentile", {}).get("99.000000", 0) / 1000
print(f"{d['bw'] / 1024:.1f},{d['iops']:.0f},{p99:.0f}")
