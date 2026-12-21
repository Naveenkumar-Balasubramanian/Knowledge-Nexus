"""Data tests: catch silent data bugs (wrong split sizes, leaks, bad cleaning)."""
import copy

import numpy as np
import pytest

from my_project import data
from my_project.config import load_config


@pytest.fixture()
def cfg(tmp_path):
    c = copy.deepcopy(load_config())
    c["data"]["n_samples"] = 400
    c["paths"].update(raw=str(tmp_path / "raw.csv"), interim=str(tmp_path / "clean.csv"),
                      processed_dir=str(tmp_path / "processed"))
    return c


def test_split_fractions_add_up():
    s = load_config()["data"]["split"]
    assert abs(s["train"] + s["val"] + s["test"] - 1.0) < 1e-9


def test_clean_removes_missing_and_impossible_values(cfg):
    data.download_raw(cfg)
    data.clean(cfg)
    header, x = data.read_csv(cfg["paths"]["interim"])
    assert not np.isnan(x).any()
    t = header.index("engine_temp_c")
    assert x[:, t].max() <= 150


def test_splits_do_not_overlap_and_cover_all_rows(cfg):
    data.download_raw(cfg)
    data.clean(cfg)
    data.split(cfg)
    _, clean = data.read_csv(cfg["paths"]["interim"])
    rows = {}
    for name in ("train", "val", "test"):
        _, x = data.read_csv(f"{cfg['paths']['processed_dir']}/{name}.csv")
        rows[name] = {tuple(r) for r in x}
    assert not rows["train"] & rows["test"]          # no leak between train and test
    assert not rows["train"] & rows["val"]
    assert sum(len(r) for r in rows.values()) == len(clean)
