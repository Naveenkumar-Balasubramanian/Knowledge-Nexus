# 04 Experiments: change the LLM, predict, run, compare

> [!WARNING]
> **Heads-up: how this content was made.** This worksheet was written **with the help of Claude** (Anthropic's AI assistant). The baseline numbers come from a real run on a 2-core CPU. The other expectations explain the direction and the reason; your exact numbers will differ. The **Actual** column is yours to fill in.

[← 03 Build an LLM](README.md) · Before: [03 experiments](../03_AI-Basics-Neural-Networks/EXPERIMENTS.md) · Next: [05 agent experiments](../05_Build-Agent-From-Scratch/EXPERIMENTS.md)

## How to work

- Use **quick runs** of 300 steps so you can try many ideas. That took about 2 minutes on 2 cores; on a 4–8 core laptop it should be faster.
- Change **one** thing in `config.py` (or the file named in the table), then train and look at the result.
- Undo afterwards with `git checkout config.py model.py step2_data.py`.

```bash
cd 11_AI-Agents/04_Build-LLM-From-Scratch
python step2_data.py                       # once (and again after any vocab or data change)
python step4_train.py --steps 300          # quick run: note the "Best validation loss"
python step5_generate.py --prompt "## Secure boot" --tokens 80     # one sample of text
```

**The scale:**
- A loss of **6.24** means random guessing (ln 512).
- **Lower is better.**
- The 300-step baseline reached **3.74**. A full run of 1500 steps reached **2.86**.
- A difference of less than about 0.05 is noise.

> **Important:** after changing `vocab_size` or the training text, delete `out/tokens.npy` and `out/tokenizer.json` and run `step2_data.py` again. Otherwise the old tokens are reused.

## Troubleshooting

### `ModuleNotFoundError: No module named 'torch'`

**What you see:**
- When you run from Visual Studio (F5 or Ctrl+F5), the console shows a traceback ending in `ModuleNotFoundError: No module named 'torch'`, then "Press any key to continue".
- Or the editor stops at the line `import torch` with **Exception Thrown**.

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
   | Location | the project folder, `D:\Knowledge-Nexus\11_AI-Agents\04_Build-LLM-From-Scratch\` |
   | Install packages from file | `requirements.txt` in that folder |
   | Set as current environment | ticked |

3. Wait until the **Output** window says the packages are installed. The first time takes a few minutes; for project 04, PyTorch is a large download.
4. Run again with **Ctrl+F5**.

![Visual Studio "Add environment" dialog: Virtual environment, name env, base interpreter Python 3.14, packages from requirements.txt](../diagrams/vs-add-environment.png)

*The dialog for project 02. For other projects, only Project, Location and the requirements file path change.*

Shortcut: if Visual Studio shows a yellow bar saying *"requirements.txt" was detected*, click **Create virtual environment**. It opens the same dialog.

**Fix from a command prompt** (installs into your main Python; this only works if that is the interpreter shown **in bold** under *Python Environments* in Visual Studio):

```bat
cd D:\Knowledge-Nexus\11_AI-Agents\04_Build-LLM-From-Scratch
py -m pip install torch --index-url https://download.pytorch.org/whl/cpu
py -m pip install -r requirements.txt
```

**If pip says** `No matching distribution found for ...==x.y`: your Python is older than the pinned versions need. Check with `py --version` (3.11 or newer is best), or install without the pins: `py -m pip install torch numpy matplotlib pytest`.

**Still the same error after installing?** Visual Studio is running a different Python. Open *Python Environments* and make sure the environment you just created (`env`) is the bold, active one. If it isn't, right-click it and choose **Activate Environment**.

**About the torch line:** on **Windows**, the normal `pip install torch` (and so the *Add Environment* dialog) already installs the CPU-only build, so you don't need the extra line. On **Linux** (your Ubuntu VM), the default build includes the large GPU libraries; install from the CPU index first, as shown, to save several GB.


## Experiments

| # | Change | Expectation (what and why) | Actual: best val loss, time | Actual: one generated line | Notes: what I learned |
|---|---|---|---|---|---|
| 0 | **Baseline**, `--steps 300` | Validation loss about **3.74**, about 2 minutes. Text with Markdown-like pieces but mostly fragments. | | | |
| 1 | `n_layer = 1` | Validation loss **higher** (worse), training faster. One block can't combine much context. | | | |
| 2 | `n_layer = 6`, `n_embd = 192` | **Slower** per step (2–3×). At only 300 steps the gain is small; it shows with more steps. Bigger models need more training to pay off. | | | |
| 3 | `block_size = 32` | Faster per step, validation loss **a bit worse**. Text loses longer structure (tables, sentences), because the model sees only 32 tokens back. | | | |
| 4 | `dropout = 0.0` and `--steps 1500` | The gap between **train and validation grows** (overfitting): train keeps falling while validation stalls. Compare with the full baseline: train 2.52 / validation 2.86. | | | |
| 5 | `learning_rate = 3e-2` | **Unstable:** the loss jumps, or ends worse than the baseline. The step is too big. | | | |
| 6 | `learning_rate = 3e-4` | **Learns slowly:** validation loss clearly higher than 3.74 after 300 steps. | | | |
| 7 | `batch_size = 8` | Each step is faster, but the gradients are **noisier**, so the loss is worse after 300 steps (it sees 4× less text). | | | |
| 8 | `vocab_size = 256`, then rerun step 2 | No BPE merges, just raw bytes: **about 1 character per token** (step 2 prints this). The loss per token is **not comparable** with other runs. Text quality after 300 steps is worse, because the context covers fewer characters. | | | |
| 9 | `vocab_size = 1024`, then rerun step 2 | **Fewer tokens** per text (more characters per token); each token is harder to predict, so the loss per token goes **up**. The tokenizer trains more slowly. | | | |
| 10 | In `model.py`, comment out the line `att = att.masked_fill(...)` (the causal mask) | Training loss **falls very fast**, because the model can now see the next token: it's cheating. Generation becomes **garbage**, because at generation time there is no future to copy. Run `python -m pytest -q`: the causal test fails. | | | |
| 11 | Train on one folder only: in `step2_data.py`, keep `files` that start with `20_Regulatory/CRA`, then rerun step 2 | Much less data: it **overfits** quickly (train ≪ validation). Its text sounds like the CRA pages: "manufacturer", "vulnerability", "Annex". The data decides what the model "knows". | | | |
| 12 | Generate with `--temperature 0.3` | **Repetitive** and safe: the same likely words loop. | | | |
| 13 | Generate with `--temperature 1.5` | **Wild:** odd words, broken Markdown. Temperature is just "how flat" the probability distribution is. | | | |
| 14 | `python step5_generate.py --show-probs "The boot"`, then `"Qualcomm"` | You see the model's **top 10 next tokens**. After a full training run they make more sense than after 300 steps. This is literally all an LLM does. | | | |
| 15 | `step3_attention_by_hand.py`: change the 4 words, or delete the mask lines | Without the mask, `the` also attends to later words. Every row still sums to 1. | | | |

## Own ideas

| # | Change | My expectation | Actual | Notes |
|---|---|---|---|---|
| 16 | | | | |
| 17 | | | | |

**What you should take away:**
- An LLM is the same training loop as in 03, predicting the next token.
- Data, context length and training time shape what it can do.
- The causal mask is what makes generation possible.
- Temperature and top-k are decoding choices, not learning.

Next: [05 agent experiments](../05_Build-Agent-From-Scratch/EXPERIMENTS.md).
