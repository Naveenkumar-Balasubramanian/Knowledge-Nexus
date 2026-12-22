"""features.py - turn raw columns into the numbers the model learns from.

Values that matter:
  features.add_ratio_feature  -> adds 'temp per 1000 rpm' (feature engineering)
  features.scaling            -> 'standard': (x - mean) / std   |   'none': raw values (for the experiment)

IMPORTANT: mean and std are learned on the TRAIN split only and saved with the model.
Using test data here would leak information and make the score look better than it is.
"""
import numpy as np


def engineer(x: np.ndarray, names: list[str], cfg: dict) -> tuple[np.ndarray, list[str]]:
    if cfg["features"]["add_ratio_feature"]:
        t, r = names.index("engine_temp_c"), names.index("rpm")
        ratio = x[:, t] / (x[:, r] / 1000.0)
        x = np.column_stack([x, ratio])
        names = names + ["temp_per_krpm"]
    return x, names


class StandardScaler:
    """Learns mean and standard deviation per column; applies (x - mean) / std."""

    def fit(self, x: np.ndarray) -> "StandardScaler":
        self.mean = x.mean(axis=0)
        self.std = x.std(axis=0) + 1e-8          # avoid division by zero
        return self

    def transform(self, x: np.ndarray) -> np.ndarray:
        return (x - self.mean) / self.std
