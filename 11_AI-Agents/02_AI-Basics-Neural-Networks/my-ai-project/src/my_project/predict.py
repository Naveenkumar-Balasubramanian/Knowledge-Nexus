"""predict.py - load the trained model and use it on NEW readings (this is "inference").

Example:
  python run.py predict --engine_temp_c 118 --rpm 3000 --vibration_g 2.4 --battery_v 13.6 --oil_pressure_bar 1.8
It applies exactly the same feature engineering and scaling that training used (saved in models/model.npz).
"""
import argparse

import numpy as np

from .config import load_config, path_of
from .features import StandardScaler
from .model import MLP


def load_model(path) -> dict:
    if not path.exists():
        raise SystemExit(f"No trained model at {path}. Run:  python run.py train")
    d = np.load(path)
    m = MLP(d["W1"].shape[0], d["W1"].shape[1], str(d["activation"]))
    m.W1, m.b1, m.W2, m.b2 = d["W1"], d["b1"], d["W2"], d["b2"]
    sc = StandardScaler()
    sc.mean, sc.std = d["mean"], d["std"]
    return {"model": m, "scaler": sc, "names": [str(n) for n in d["names"]], "add_ratio": bool(d["add_ratio"])}


def predict_proba(bundle: dict, x: np.ndarray, raw_names: list[str]) -> np.ndarray:
    if bundle["add_ratio"]:
        t, r = raw_names.index("engine_temp_c"), raw_names.index("rpm")
        x = np.column_stack([x, x[:, t] / (x[:, r] / 1000.0)])
    return bundle["model"].forward(bundle["scaler"].transform(x))


def main(argv=None) -> None:
    cfg = load_config()
    feats = cfg["data"]["features"]
    ap = argparse.ArgumentParser(description="Predict ECU fault probability for one reading")
    defaults = {"engine_temp_c": 90, "rpm": 2500, "vibration_g": 0.8, "battery_v": 13.8, "oil_pressure_bar": 3.5}
    for f in feats:
        ap.add_argument(f"--{f}", type=float, default=defaults.get(f, 0.0))
    args = ap.parse_args(argv)
    x = np.array([[getattr(args, f) for f in feats]])
    p = float(predict_proba(load_model(path_of(cfg, "model")), x, feats)[0])
    label = "FAULT" if p >= cfg["evaluate"]["threshold"] else "OK"
    print(f"[predict] input {dict(zip(feats, x[0].tolist()))}")
    print(f"[predict] fault probability {p:.3f} -> {label} (threshold {cfg['evaluate']['threshold']})")


if __name__ == "__main__":
    main()
