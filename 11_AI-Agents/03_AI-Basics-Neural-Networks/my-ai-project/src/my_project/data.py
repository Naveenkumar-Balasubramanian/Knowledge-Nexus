"""data.py - get the data, clean it, split it.

Steps (each writes a file, so you can open and inspect it):
  1. download_raw()   -> data/raw/sensor_readings.csv      (here: simulated ECU sensor log)
  2. clean()          -> data/interim/sensor_clean.csv     (drop missing values and impossible readings)
  3. split()          -> data/processed/train.csv, val.csv, test.csv

Values that matter (all from configs/train.yaml):
  data.n_samples, data.features, data.target, data.valid_ranges, data.split.*, data.stratify, project.seed
"""
import csv

import numpy as np

from .config import load_config, path_of, rel

COLUMNS = ["engine_temp_c", "rpm", "vibration_g", "battery_v", "oil_pressure_bar", "fault"]


def download_raw(cfg: dict) -> None:
    """Stand-in for downloading data: simulate an ECU log with realistic problems."""
    rng = np.random.default_rng(cfg["project"]["seed"])
    n = cfg["data"]["n_samples"]
    temp = rng.normal(90, 12, n)
    rpm = rng.normal(2500, 900, n).clip(600, 7000)
    vib = rng.gamma(2.0, 0.4, n)
    batt = rng.normal(13.8, 0.5, n)
    oil = rng.normal(3.5, 0.8, n)
    # Hidden rule the model must discover: hot + low oil pressure + vibration -> fault
    score = 0.09 * (temp - 95) - 1.6 * (oil - 3.0) + 1.2 * (vib - 1.0) + rng.normal(0, 0.8, n)
    fault = (score > 1.2).astype(int)
    rows = np.column_stack([temp, rpm, vib, batt, oil, fault]).astype(object)
    # Real data is messy: add missing values and impossible sensor readings
    for i in rng.choice(n, size=n // 50, replace=False):
        rows[i, rng.integers(0, 5)] = ""                     # missing value
    for i in rng.choice(n, size=n // 100, replace=False):
        rows[i, 0] = 999.0                                    # broken temperature sensor
    out = path_of(cfg, "raw")
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow([x if x == "" else (int(x) if j == 5 else round(float(x), 3)) for j, x in enumerate(r)])
    print(f"[data] raw: {n} rows -> {rel(out)}")


def read_csv(path) -> tuple[list[str], np.ndarray]:
    with open(path, encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = [[float(x) if x != "" else np.nan for x in r] for r in reader]
    return header, np.array(rows, dtype=float)


def write_csv(path, header, array) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(array.tolist())


def clean(cfg: dict) -> None:
    header, x = read_csv(path_of(cfg, "raw"))
    keep = ~np.isnan(x).any(axis=1)                          # rule 1: no missing values
    for col, (lo, hi) in cfg["data"]["valid_ranges"].items():  # rule 2: physically possible
        j = header.index(col)
        keep &= (x[:, j] >= lo) & (x[:, j] <= hi)
    write_csv(path_of(cfg, "interim"), header, x[keep])
    print(f"[data] clean: kept {keep.sum()} of {len(x)} rows")


def split(cfg: dict) -> None:
    header, x = read_csv(path_of(cfg, "interim"))
    rng = np.random.default_rng(cfg["project"]["seed"])
    s = cfg["data"]["split"]
    y = x[:, header.index(cfg["data"]["target"])]
    groups = [np.flatnonzero(y == c) for c in np.unique(y)] if cfg["data"]["stratify"] else [np.arange(len(x))]
    parts = {"train": [], "val": [], "test": []}
    for idx in groups:                                        # split each class the same way
        idx = rng.permutation(idx)
        n_tr, n_va = int(len(idx) * s["train"]), int(len(idx) * s["val"])
        parts["train"] += list(idx[:n_tr])
        parts["val"] += list(idx[n_tr:n_tr + n_va])
        parts["test"] += list(idx[n_tr + n_va:])
    out = path_of(cfg, "processed_dir")
    for name, idx in parts.items():
        write_csv(out / f"{name}.csv", header, x[rng.permutation(idx)])
        print(f"[data] {name}: {len(idx)} rows, fault rate {y[idx].mean():.2%}")


def load_split(cfg: dict, name: str) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """Return X (features), y (labels) and the feature names for train / val / test."""
    header, x = read_csv(path_of(cfg, "processed_dir") / f"{name}.csv")
    cols = [header.index(c) for c in cfg["data"]["features"]]
    return x[:, cols], x[:, header.index(cfg["data"]["target"])], list(cfg["data"]["features"])


def main() -> None:
    cfg = load_config()
    download_raw(cfg)
    clean(cfg)
    split(cfg)


if __name__ == "__main__":
    main()
