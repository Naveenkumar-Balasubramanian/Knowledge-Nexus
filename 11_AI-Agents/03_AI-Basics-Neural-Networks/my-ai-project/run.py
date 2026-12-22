#!/usr/bin/env python3
"""run.py - one entry point for every step (works on Windows without 'make').

  python run.py data       get, clean and split the data
  python run.py train      train and save the best model
  python run.py evaluate   score the model on the test split
  python run.py predict --engine_temp_c 118 --oil_pressure_bar 1.8 --vibration_g 2.4
  python run.py all        data -> train -> evaluate -> one example prediction
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from my_project import data, evaluate, predict, train  # noqa: E402

STEPS = {"data": data.main, "train": train.main, "evaluate": evaluate.main}


def main() -> None:
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    if step == "predict":
        predict.main(sys.argv[2:])
    elif step == "all":
        for name in ("data", "train", "evaluate"):
            print(f"\n=== {name} ===")
            STEPS[name]()
        print("\n=== predict (example: hot engine, low oil pressure) ===")
        predict.main(["--engine_temp_c", "118", "--oil_pressure_bar", "1.8", "--vibration_g", "2.4"])
    elif step in STEPS:
        STEPS[step]()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
