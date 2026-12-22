# 02 Experiments: change one thing, predict, run, compare

> [!WARNING]
> **Heads-up: how this content was made.** This worksheet was written **with the help of Claude** (Anthropic's AI assistant). The expected results were checked by running the project once; your numbers can differ slightly. The **Actual** column is yours to fill in.

[← 02 AI basics](README.md) · The project: [my-ai-project](my-ai-project/README.md) · Next worksheet: [03 LLM experiments](../03_Build-LLM-From-Scratch/EXPERIMENTS.md)

## How to work

1. Run the **baseline** once and write its numbers in row 0.
2. For each experiment, change **one** value in `my-ai-project/configs/train.yaml`.
3. Before you run, read the expectation and **write your own guess** in the Notes column.
4. Run it and fill in **Actual**.
5. Undo the change: `git checkout configs/train.yaml`.

```bash
cd 11_AI-Agents/02_AI-Basics-Neural-Networks/my-ai-project
python run.py all            # data -> train -> evaluate; takes a few seconds
# the scores are printed at the end, and saved in reports/metrics.json
# the loss curve is in reports/figures/loss_curve.png
```

**What the four scores mean:**
- **Accuracy:** share of all rows predicted right.
- **Precision:** of the rows flagged "fault", how many really are faults.
- **Recall:** of the real faults, how many were found.
- **F1:** a single number that balances precision and recall.

About 8% of rows are faults, so a model that **always says "OK"** still gets about 92% accuracy. Watch recall.

## Troubleshooting

### `ModuleNotFoundError: No module named 'numpy'`

**What you see:**
- When you run from Visual Studio (F5 or Ctrl+F5), the console shows a traceback ending in `ModuleNotFoundError: No module named 'numpy'`, then "Press any key to continue".
- Or the editor stops at the line `import numpy` with **Exception Thrown**.

**Why:** the code is fine. The Python that Visual Studio runs doesn't have the project's packages installed yet.

**Fix in Visual Studio** (once per project; this is the fix that worked):
1. In **Solution Explorer**, right-click **Python Environments** (under the project) and choose **Add Environment…**.
2. Fill in the dialog as in the picture, then click **Create**:

   | Field | Value |
   |---|---|
   | Left side | **Virtual environment** |
   | Project | this project |
   | Name | `env` |
   | Base interpreter | your Python 3 (3.11 or newer; for example 3.14) |
   | Location | the project folder, `D:\Knowledge-Nexus\11_AI-Agents\02_AI-Basics-Neural-Networks\my-ai-project\` |
   | Install packages from file | `requirements.txt` in that folder |
   | Set as current environment | ticked |

3. Wait until the **Output** window says the packages are installed. The first time takes a few minutes; for project 03, PyTorch is a large download.
4. Run again with **Ctrl+F5**.

![Visual Studio "Add environment" dialog: Virtual environment, name env, base interpreter Python 3.14, packages from requirements.txt](../diagrams/vs-add-environment.png)

*The dialog for project 02. For other projects, only Project, Location and the requirements file path change.*

Shortcut: if Visual Studio shows a yellow bar saying *"requirements.txt" was detected*, click **Create virtual environment**. It opens the same dialog.

**Fix from a command prompt** (installs into your main Python; this only works if that is the interpreter shown **in bold** under *Python Environments* in Visual Studio):

```bat
cd D:\Knowledge-Nexus\11_AI-Agents\02_AI-Basics-Neural-Networks\my-ai-project
py -m pip install -r requirements.txt
```

**If pip says** `No matching distribution found for ...==x.y`: your Python is older than the pinned versions need. Check with `py --version` (3.11 or newer is best), or install without the pins: `py -m pip install numpy pyyaml matplotlib pytest`.

**Still the same error after installing?** Visual Studio is running a different Python. Open *Python Environments* and make sure the environment you just created (`env`) is the bold, active one. If it isn't, right-click it and choose **Activate Environment**.


## Experiments

| # | Change in `configs/train.yaml` | Expectation (what and why) | Actual: acc / precision / recall / F1, best epoch | Notes: what I learned |
|---|---|---|---|---|
| 0 | **Baseline**, no change | Accuracy about 0.96, precision about 0.83, recall about 0.63, F1 about 0.71. Best validation loss near epoch 100. | | |
| 1 | `learning_rate: 0.5` | **Much faster:** the best epoch is around 10 instead of about 100. A similar or slightly lower score, and a jumpier loss curve. Big steps learn fast but overshoot. | | |
| 2 | `learning_rate: 0.001` | **Too slow:** after 200 epochs it still hasn't learned the faults. It predicts "OK" for everything: recall 0, accuracy only about 0.92 (the share of "OK" rows). | | |
| 3 | `hidden_units: 1` | **Almost no change.** This problem is nearly linear, so one neuron is enough. A bigger model isn't automatically better. | | |
| 4 | `hidden_units: 64` | **No real gain**, with about 4× the parameters (check the parameter count the run prints). More capacity can't help when the data is the limit. | | |
| 5 | `threshold: 0.3` (under `evaluate`) | **Recall goes up and precision goes down:** more faults are caught, with more false alarms. The training doesn't change at all; only the decision rule does. | | |
| 6 | `threshold: 0.8` | **Recall drops sharply** (it misses most faults); precision stays high. In a car, which error is worse? | | |
| 7 | `scaling: none` (under `features`) | **It breaks:** rpm (thousands) swamps battery voltage (about 12). It predicts all "OK": recall 0, accuracy about 0.92. Look at the accuracy: it still looks good. | | |
| 8 | `add_ratio_feature: false` | **Slightly worse** recall and F1: the engineered feature helped a little. | | |
| 9 | Remove `oil_pressure_bar` from `data.features` | **Big drop, recall about 0:** low oil pressure is the main fault signal. That's how you find which input matters. | | |
| 10 | `n_samples: 300` (under `data`) | **Too little data:** only about 25 fault rows, and the model doesn't learn them (recall about 0). Data beats model size. | | |
| 11 | `activation: tanh` | **About the same.** For a small network, the choice of activation matters little. | | |
| 12 | `init_scale: 5.0` | Still trains, with slightly different numbers. Huge starting weights can slow training or make it unstable; small starting weights are the safe default. | | |
| 13 | `epochs: 1000` and `early_stopping_patience: 1000` | The **training** loss keeps falling, but the **validation** loss flattens or rises (overfitting). The test score barely changes, because the best checkpoint is saved. | | |
| 14 | `seed: 7` (under `project`) | **Small changes** in every number. Your result has some noise: compare experiments against this spread, not against zero. | | |

## Own ideas

| # | Change | My expectation | Actual | Notes |
|---|---|---|---|---|
| 15 | | | | |
| 16 | | | | |

**What you should take away:**
- Learning rate, data and features matter more than model size.
- Accuracy alone can lie.
- The threshold is a product decision, not a training decision.

The same rules apply to the LLM in [03](../03_Build-LLM-From-Scratch/EXPERIMENTS.md).
