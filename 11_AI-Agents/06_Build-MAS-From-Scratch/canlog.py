"""A fake 10-second CAN-bus log with one attack, plus three simple detectors.

Normal traffic: 4 ECU messages, each sent at its own fixed period.
Attack (6.0 s - 7.0 s): the speed message 0x244 is injected every 1 ms (spoofing/flooding),
and an unknown ID 0x666 appears (probing). Everything is generated from a seed: no real vehicle data.
"""
import random
from collections import Counter, defaultdict

PERIODS = {0x0C0: 0.010, 0x1A0: 0.020, 0x244: 0.050, 0x3E8: 0.100}     # id -> seconds between frames
ATTACK = (6.0, 7.0)
LEARN = 3.0                                                              # first 3 s are known-good


def make_log(seed: int = 7) -> list[tuple[float, int]]:
    rnd = random.Random(seed)
    frames = []
    for cid, period in PERIODS.items():
        t = rnd.uniform(0, period)
        while t < 10.0:
            frames.append((round(t + rnd.uniform(-0.0005, 0.0005), 4), cid))
            t += period
    t = ATTACK[0]
    while t < ATTACK[1]:
        frames.append((round(t, 4), 0x244))
        t += 0.001
    for k in range(5):
        frames.append((round(6.2 + 0.15 * k, 4), 0x666))
    return sorted(frames)


def _baseline(log):
    learn = [(t, c) for t, c in log if t < LEARN]
    rate = {c: n / LEARN for c, n in Counter(c for _, c in learn).items()}
    return rate


def rate_detector(log, factor: float = 3.0) -> list[dict]:
    """Flag a 1-second window where an ID is sent more than `factor` x its normal rate."""
    base = _baseline(log)
    counts = Counter((int(t), c) for t, c in log if t >= LEARN and c in base)
    return [{"window": w, "can_id": hex(c), "check": "rate", "evidence": f"{n}/s vs normal {base[c]:.0f}/s"}
            for (w, c), n in sorted(counts.items()) if n > factor * base[c]]


def unknown_id_detector(log) -> list[dict]:
    """Flag IDs never seen in the known-good first seconds."""
    known = set(_baseline(log))
    seen = defaultdict(int)
    for t, c in log:
        if t >= LEARN and c not in known:
            seen[(int(t), c)] += 1
    return [{"window": w, "can_id": hex(c), "check": "unknown-id", "evidence": f"{n} frames of an unknown ID"}
            for (w, c), n in sorted(seen.items())]


def interval_detector(log, ratio: float = 0.5) -> list[dict]:
    """Flag an ID whose gap between two frames is less than `ratio` x its normal period."""
    last, out = {}, {}
    for t, c in log:
        if c in PERIODS and c in last and t >= LEARN and (t - last[c]) < ratio * PERIODS[c]:
            k = (int(t), c)
            out[k] = min(out.get(k, 1.0), t - last[c])
        last[c] = t
    return [{"window": w, "can_id": hex(c), "check": "interval", "evidence": f"gap {g * 1000:.1f} ms vs normal {PERIODS[c] * 1000:.0f} ms"}
            for (w, c), g in sorted(out.items())]


def verify(finding: dict, log) -> bool:
    """Independent re-check of one finding against the raw log (used by the Reviewer)."""
    w, c = finding.get("window"), finding.get("can_id")
    all_findings = rate_detector(log) + unknown_id_detector(log) + interval_detector(log)
    return any(f["window"] == w and f["can_id"] == c for f in all_findings)
