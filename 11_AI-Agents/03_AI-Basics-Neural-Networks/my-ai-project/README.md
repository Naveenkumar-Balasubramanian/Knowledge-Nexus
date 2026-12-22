# my-ai-project: the standard ML project layout, filled in and runnable

> [!WARNING]
> **Heads-up: how this content was made.** This example project was written **with the help of Claude** (Anthropic's AI assistant). Every step was run and its 7 tests pass. The data is **simulated**, so the numbers only teach the workflow; they say nothing about real ECUs.

[← AI basics](../README.md) · This is the layout from [Part A2](../README.md#a2-the-folder-layout), with real content in every file.

**The task:** predict whether an engine ECU has a **fault** (1) or is **OK** (0) from five sensor readings:
engine temperature, rpm, vibration, battery voltage and oil pressure. It is deliberately small. It uses only
NumPy (no GPU, no PyTorch), so you can read every line and run it in a few seconds.

## 1. Run it

```bash
cd 11_AI-Agents/03_AI-Basics-Neural-Networks/my-ai-project
python -m venv .venv
.venv\Scripts\activate            # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python run.py all                 # data -> train -> evaluate -> one prediction
python -m pytest -q               # 7 tests
```

| Command | What it does |
|---|---|
| `python run.py data` | creates `data/raw`, cleans it into `data/interim`, splits it into `data/processed` |
| `python run.py train` | trains, saves the best model to `models/model.npz`, draws the loss curve |
| `python run.py evaluate` | scores the model on the test split, writes `reports/metrics.json` and the confusion matrix |
| `python run.py predict --engine_temp_c 118 --oil_pressure_bar 1.8 --vibration_g 2.4` | predicts for one new reading |
| `make all` / `make test` | the same steps on Linux/Mac (the `Makefile` calls `run.py`) |

- **VS Code:** open this folder. **Run and Debug** has one ready-made configuration per step ([.vscode/launch.json](.vscode/launch.json)).
- **Visual Studio:** open [my-ai-project.sln](my-ai-project.sln). This needs the Python development workload. F5 runs `run.py all`; change the step in *Project → Properties → Debug → Script Arguments*.

What a run prints:

```text
[data] raw: 2000 rows -> data/raw/sensor_readings.csv
[data] clean: kept 1940 of 2000 rows
[data] train: 1358 rows, fault rate 8.25%
[train] 1358 train / 291 val rows, 6 features, 129 parameters
[train] early stop at epoch 123: no val improvement for 20 epochs
[train] best val loss 0.1012 at epoch 103 -> models/model.npz
[evaluate] accuracy 0.959  precision 0.833  recall 0.625  f1 0.714
[predict] fault probability 0.999 -> FAULT (threshold 0.5)
```

```mermaid
flowchart LR
  CFG["configs/train.yaml<br/>(all values)"] -.-> D & T & E & P
  D["data.py"] -->|"raw → interim → processed"| F["features.py<br/>engineer + scale"]
  F --> T["train.py<br/>uses model.py"]
  T -->|"models/model.npz"| E["evaluate.py"]
  T -->|"models/model.npz"| P["predict.py"]
  T -->|"loss curve"| R["reports/"]
  E -->|"metrics.json,<br/>confusion matrix"| R
```

## 2. Every file, and the values or parameters inside it

### Top level

| File | Purpose | Values / parameters it holds |
|---|---|---|
| [README.md](README.md) | What the project does, how to run it, results | This page |
| [requirements.txt](requirements.txt) | Exact library versions, so it runs the same everywhere | `numpy==2.5.3`, `PyYAML==6.0.3`, `matplotlib==3.11.2`, `pytest==9.1.1` |
| [run.py](run.py) | One entry point for every step (works on Windows without `make`) | Step name: `data`, `train`, `evaluate`, `predict`, `all` |
| [Makefile](Makefile) | Short commands on Linux/Mac | `PY` (which Python to use); targets `data train eval predict all test clean` |
| [.gitignore](.gitignore) | Keeps data, models and outputs out of git | Patterns: `data/raw/*`, `models/*`, `reports/figures/*`… |

### configs/train.yaml: every number lives here

[configs/train.yaml](configs/train.yaml). Change a value, re-run, compare. Nothing is hard-coded in `src/`.

| Section | Key | Value | Meaning |
|---|---|---|---|
| `project` | `seed` | `42` | Random seed: same seed + same config = same result |
| `paths` | `raw`, `interim`, `processed_dir`, `model`, `history`, `metrics`, `figures` | file paths | Where every step reads and writes |
| `data` | `n_samples` | `2000` | Rows the simulated download creates |
| | `target` | `fault` | Column to predict |
| | `features` | 5 sensor names | Input columns |
| | `valid_ranges` | e.g. `engine_temp_c: [-40, 150]` | Physical limits; rows outside them are sensor errors and are dropped |
| | `split` | `train 0.70`, `val 0.15`, `test 0.15` | Must add up to 1.0 (checked in `config.py`) |
| | `stratify` | `true` | Same fault ratio in every split |
| `features` | `scaling` | `standard` | (x − mean) / std, learned on train only |
| | `add_ratio_feature` | `true` | Adds the engineered feature "temperature per 1000 rpm" |
| `model` | `hidden_units` | `16` | Neurons in the hidden layer (capacity) |
| | `activation` | `relu` | Non-linearity (`relu` or `tanh`) |
| | `init_scale` | `0.5` | Size of the random starting weights |
| `train` | `epochs` | `200` | Maximum passes over the training data |
| | `batch_size` | `64` | Rows per gradient step |
| | `learning_rate` | `0.05` | Step size of gradient descent |
| | `l2` | `0.0001` | Weight decay against overfitting |
| | `early_stopping_patience` | `20` | Stop after 20 epochs without validation improvement |
| | `log_every` | `20` | Print progress every 20 epochs |
| `evaluate` | `threshold` | `0.5` | Probability above which we say "fault" |

### data/: never committed

| Folder | File produced | What is in it |
|---|---|---|
| `data/raw/` | `sensor_readings.csv` | Original data, never edited: 2000 rows, 5 sensors + `fault`, with 40 missing values and 20 impossible temperatures (999 °C), like a real log |
| `data/interim/` | `sensor_clean.csv` | After cleaning: missing and out-of-range rows removed (1940 rows) |
| `data/processed/` | `train.csv`, `val.csv`, `test.csv` | Final splits, 70 / 15 / 15 %, same fault rate in each |

### notebooks/

| File | Purpose | What it looks at |
|---|---|---|
| [01_explore.ipynb](notebooks/01_explore.ipynb) | Exploration only; nothing here is used by the pipeline | Missing values, impossible readings, class balance (faults are only about 8 %), sensor histograms for OK vs fault |

### src/my_project/: the real code

| File | Does | Reads these values | Produces |
|---|---|---|---|
| [config.py](src/my_project/config.py) | Loads the YAML once; checks the split adds to 1.0; resolves paths | The whole config | `cfg` dictionary, `ROOT` folder |
| [data.py](src/my_project/data.py) | `download_raw()` (simulated), `clean()`, `split()`, `load_split()` | `seed`, `n_samples`, `features`, `target`, `valid_ranges`, `split`, `stratify` | The three data folders |
| [features.py](src/my_project/features.py) | Feature engineering (temp per 1000 rpm) and `StandardScaler` | `add_ratio_feature`, `scaling` | Scaled feature matrix; `mean` and `std` (saved with the model) |
| [model.py](src/my_project/model.py) | The network: inputs → 16 hidden (ReLU) → 1 output (sigmoid); forward, backward, update | `hidden_units`, `activation`, `init_scale` | Learned parameters `W1`, `b1`, `W2`, `b2` (129 numbers here) |
| [train.py](src/my_project/train.py) | Mini-batch training loop, validation, early stopping, checkpoint, log | `epochs`, `batch_size`, `learning_rate`, `l2`, `early_stopping_patience`, `log_every` | `models/model.npz`, `reports/train_history.csv`, `reports/figures/loss_curve.png` |
| [evaluate.py](src/my_project/evaluate.py) | Scores the model **once** on the test split | `threshold` | `reports/metrics.json` (accuracy, precision, recall, F1, confusion matrix), `confusion_matrix.png` |
| [predict.py](src/my_project/predict.py) | Loads the model and applies the **same** feature engineering and scaling to new input | `threshold`, sensor values from the command line | Fault probability and label |

### models/ and reports/: outputs, never committed

| File | Contents |
|---|---|
| `models/model.npz` | `W1, b1, W2, b2` (weights), `mean, std` (scaler from training), `names` (feature order), `activation`, `add_ratio`: everything `predict.py` needs |
| `reports/train_history.csv` | `epoch, train_loss, val_loss` for every epoch |
| `reports/metrics.json` | `accuracy, precision, recall, f1, confusion_matrix {tp, fp, fn, tn}, threshold, n_test` |
| `reports/figures/loss_curve.png` | Train and validation loss, with the best epoch marked |
| `reports/figures/confusion_matrix.png` | Predicted vs actual on the test set |

### tests/

| File | Checks |
|---|---|
| [conftest.py](tests/conftest.py) | Makes `import my_project` work without installing |
| [test_data.py](tests/test_data.py) | The split adds to 1.0; cleaning removes missing and impossible values; train/val/test don't overlap (**no data leak**) and cover every row |
| [test_model.py](tests/test_model.py) | Output shape and range [0, 1]; backpropagation gradient matches a numerical estimate; the model can learn a simple rule |
| [test_metrics.py](tests/test_metrics.py) | Precision, recall and accuracy on a case small enough to check by hand |

## 3. Read the results

- **Accuracy 0.959 looks great but is misleading.** Only about 8 % of rows are faults, so a model that always says "OK" would already score about 0.92.
- **Recall 0.625:** the model catches 15 of the 24 real faults in the test set. For a safety-related use, missed faults (false negatives) are usually the costliest error.
- **Precision 0.833:** of the 18 rows it flagged, 15 really were faults.

## 4. Experiments: change one value in train.yaml, re-run, compare

| Change | Command after the change | What you learn (results from our run) |
|---|---|---|
| `evaluate.threshold: 0.3` | `python run.py evaluate` | Recall rises to 0.75, precision falls to 0.75: the threshold trades missed faults against false alarms, with no retraining |
| `model.hidden_units: 2` | `python run.py train` then `evaluate` | Only 17 parameters, and the same test scores: this problem is simple, so a bigger model doesn't help |
| `train.learning_rate: 0.5` or `0.001` | `train` | Too high: the loss jumps around; too low: training stops before it converges |
| `features.add_ratio_feature: false` | `train` then `evaluate` | Whether an engineered feature helps |
| `train.l2: 0.01` | `train` | Stronger regularisation: smoother model, possibly lower recall |
| `data.split.test: 0.20` (and lower `train` so the three still add to 1.0) | `data`, `train`, `evaluate` | Smaller or larger test sets change how stable the score is |
| `project.seed: 7` | `all` | How much the results move by chance alone: run several seeds before trusting a difference |

## 5. Rules this project follows (and why)

| Rule | Where you see it |
|---|---|
| All numbers in one config file | `configs/train.yaml`; `src/` has no magic numbers |
| Raw data is never edited | `clean()` writes to `interim/`, not over `raw/` |
| Split before fitting anything | `StandardScaler` is fitted on train only, then saved with the model |
| Test set used once | Only `evaluate.py` reads `test.csv` |
| Same preprocessing at prediction time | `predict.py` loads `mean`, `std` and feature order from `model.npz` |
| Reproducible | Fixed seed, pinned versions, outputs written to files |
| Tested | Data leaks, gradients and metrics are checked automatically |
| Data and models stay out of git | `.gitignore` |
