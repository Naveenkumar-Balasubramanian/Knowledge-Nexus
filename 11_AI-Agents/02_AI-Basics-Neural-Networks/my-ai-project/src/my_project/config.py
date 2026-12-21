"""config.py - load configs/train.yaml once and give every module the same settings.

ROOT is the project folder, so paths in the YAML work wherever you start Python from.
"""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]          # .../my-ai-project


def load_config(path: str | Path = "configs/train.yaml") -> dict:
    path = Path(path)
    if not path.is_absolute():
        path = ROOT / path
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    split = cfg["data"]["split"]
    total = split["train"] + split["val"] + split["test"]
    if abs(total - 1.0) > 1e-9:                         # catch config mistakes early
        raise ValueError(f"data.split must add up to 1.0, got {total}")
    return cfg


def path_of(cfg: dict, key: str) -> Path:
    """Absolute path for cfg['paths'][key]."""
    return ROOT / cfg["paths"][key]


def rel(path: Path) -> str:
    """Short path for printing, relative to the project folder."""
    try:
        return str(Path(path).relative_to(ROOT))
    except ValueError:
        return str(path)
