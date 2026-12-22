# 02. AI basics: how an AI project is organised, and how a neural network learns

> [!WARNING]
> **Heads-up: how this content was made.** This page and its code were written **with the help of Claude** (Anthropic's AI assistant). The script and its tests were run and pass. Check the linked sources before you rely on anything here.

Do this after [01 Python for beginners](../01_Python-For-Beginners/) and [02 Basic AI model](../02_BasicAIModel/README.md), and before the other projects in [11_AI-Agents](../README.md). You'll learn two things:

1. **How an AI project is structured**: which folders, which files, and in what order the work happens.
2. **How a neural network works**: neuron, layers, forward pass, loss, backpropagation, gradient descent. You'll see them in a network you can run, written in plain NumPy: [nn_from_scratch.py](nn_from_scratch.py).

---

**Hands-on worksheet:** [EXPERIMENTS.md](EXPERIMENTS.md): 14 changes to `my-ai-project`, each with the expected result and an empty *Actual* column for you to fill in.

## Part A. The structure of an AI project

### A1. The life cycle

Every AI project, from a spam filter to an LLM, goes through the same loop:

```mermaid
flowchart LR
  P["1. Problem<br/>what to predict,<br/>how to measure success"] --> D["2. Data<br/>collect, clean,<br/>label, split"]
  D --> F["3. Features / tokens<br/>turn data into numbers"]
  F --> M["4. Model<br/>choose architecture"]
  M --> T["5. Train<br/>fit weights on<br/>training data"]
  T --> E["6. Evaluate<br/>on data the model<br/>never saw"]
  E -->|"not good enough"| D
  E --> S["7. Deploy<br/>API, app, device"]
  S --> O["8. Monitor<br/>drift, errors,<br/>attacks"]
  O -->|"new data"| D
```

Most of the time goes into steps 2 and 6, not into the model.

### A2. The folder layout

A layout used by most Python ML projects (close to the "Cookiecutter Data Science" convention):

```text
my-ai-project/
├── README.md              what it does, how to run it, results
├── requirements.txt       pinned library versions (or pyproject.toml)
├── configs/
│   └── train.yaml         hyper-parameters, paths, seeds: no magic numbers in code
├── data/                  (in .gitignore: data is not code)
│   ├── raw/               original, never edited
│   ├── interim/           cleaned / intermediate
│   └── processed/         final train / validation / test splits
├── notebooks/             exploration only (01_explore.ipynb, 02_baseline.ipynb)
├── src/my_project/
│   ├── data.py            load, clean, split, Dataset/DataLoader
│   ├── features.py        tokenising, normalising, feature engineering
│   ├── model.py           the network definition
│   ├── train.py           training loop, checkpoints, logging
│   ├── evaluate.py        metrics on the test set
│   └── predict.py         load a trained model and run it on new input
├── models/                (in .gitignore) saved weights / checkpoints
├── reports/
│   └── figures/           loss curves, confusion matrices
├── tests/                 unit tests for data, model shapes, metrics
└── Makefile               make data / make train / make eval / make test
```

**See it filled in and running:** [my-ai-project/](my-ai-project/README.md) is this exact layout as a small runnable project (ECU fault prediction with NumPy), with a table explaining every file and every value in it.

| Rule | Why |
|---|---|
| Never edit `data/raw/` | you can always rebuild everything from it |
| Split data **before** you look at it closely: train / validation / test | the test set must stay unseen, or your accuracy is a lie |
| One config file for all settings | experiments are reproducible and comparable |
| Fix random seeds and pin library versions | the same command gives the same result |
| Notebooks to explore, `src/` for real code | notebooks are hard to test and review |
| Log every experiment (config, metrics, git commit) | MLflow, Weights & Biases or a simple CSV |
| Test shapes, data leaks and metrics | ML bugs are silent: the code runs, the numbers are just wrong |

### A3. Where the projects in this folder fit

| Project | Life-cycle steps it practises |
|---|---|
| [01 Python for beginners](../01_Python-For-Beginners/) | the Python you need for everything below |
| [02 Basic AI model](../02_BasicAIModel/README.md) | the same 4, 5, 6 on 5 sentences, in pure Python: tokens, training, inference |
| **03 (this one)** | 4, 5, 6 on the smallest possible problem |
| [07 Lesson 1: PDF chatbot](../07_PDF-Chatbot-Own-Model-FirstLesson/) | 2 (PDF data), 4 to 7 with real models |
| [08 Lesson 2: agents to MAS](../08_PDF-Agents-To-MAS-SecondLesson/) | 7 and 8: systems built around models |
| [09 LLM Engineering Path](../09_LLM-Engineering-Path/) | every step, for LLMs |
| [04 Build an LLM from scratch](../04_Build-LLM-From-Scratch/) | a transformer from scratch: the next step after this page |
| [12 Tiny LLM Agent](../12_Tiny_LLM_Agent/) | a tiny transformer in pure NumPy, used as an agent's brain |

---

## Part B. How a neural network works

### B1. One neuron

A neuron takes numbers in, multiplies each by a **weight**, adds a **bias**, and passes the sum
through an **activation function**:

```text
z = w1·x1 + w2·x2 + ... + b        (weighted sum)
a = f(z)                            (activation, e.g. sigmoid, tanh, ReLU)
```

```mermaid
flowchart LR
  x1(("x1")) -- "w1" --> S["Σ  + b"]
  x2(("x2")) -- "w2" --> S
  x3(("x3")) -- "w3" --> S
  S -- "z" --> A["f(z)<br/>activation"]
  A --> out(("a"))
```

The weights and bias are the only things the network **learns**. Without the activation, stacking
neurons would still be one big linear function. The non-linearity is what lets a network learn curves,
XOR, images and language.

| Activation | Formula | Output range | Typical use |
|---|---|---|---|
| Sigmoid | 1 / (1 + e^-z) | 0 to 1 | output probability for yes/no |
| Tanh | (e^z − e^-z) / (e^z + e^-z) | −1 to 1 | small hidden layers (used in the script) |
| ReLU | max(0, z) | 0 to ∞ | hidden layers of most deep networks |
| Softmax | e^zi / Σ e^zj | probabilities summing to 1 | choosing one of many classes, next token in an LLM |

### B2. Layers make a network

```mermaid
flowchart LR
  subgraph In["Input layer"]
    i1(("x1")); i2(("x2"))
  end
  subgraph Hid["Hidden layer (4 neurons, tanh)"]
    h1(("h1")); h2(("h2")); h3(("h3")); h4(("h4"))
  end
  subgraph Out["Output layer (sigmoid)"]
    o1(("p"))
  end
  i1 --> h1 & h2 & h3 & h4
  i2 --> h1 & h2 & h3 & h4
  h1 & h2 & h3 & h4 --> o1
```

This is exactly the network in the script: 2 inputs, 4 hidden neurons, 1 output, so
2×4 + 4 + 4×1 + 1 = **17 learnable numbers**. GPT-style models are the same idea with billions of
them, organised as attention and feed-forward layers.

### B3. How it learns: the four-step loop

```mermaid
flowchart LR
  F["1. Forward pass<br/>input → prediction"] --> L["2. Loss<br/>how wrong is it?"]
  L --> B["3. Backpropagation<br/>gradient of the loss<br/>for every weight"]
  B --> U["4. Gradient descent<br/>w = w − learning_rate × gradient"]
  U -->|"repeat for many epochs"| F
```

1. **Forward pass**: compute the prediction layer by layer.
2. **Loss**: one number for how wrong the predictions are. The script uses binary cross-entropy, which is large when the model is confident and wrong.
3. **Backpropagation**: the chain rule of calculus, applied from the loss back to each weight. It answers: "if I nudge this weight up a little, does the loss go up or down, and by how much?" That answer is the **gradient**.
4. **Gradient descent**: move every weight a small step **against** its gradient, so the loss goes down. The step size is the **learning rate**.

One pass over all training data is an **epoch**. Training is just this loop, repeated.

### B4. Words you'll meet everywhere

| Term | Meaning |
|---|---|
| Parameters / weights | the learned numbers (17 here; billions in an LLM) |
| Hyper-parameters | the settings you choose: layers, neurons, learning rate, epochs, batch size |
| Batch / mini-batch | how many examples are used for one gradient step |
| Overfitting | great on training data, bad on new data: it memorised instead of learning |
| Underfitting | bad on both: the model is too small or trained too little |
| Validation set | data used to tune hyper-parameters and stop training at the right time |
| Test set | data used once, at the end, to report the real score |
| Regularisation | dropout, weight decay, early stopping: ways to fight overfitting |
| Optimiser | the update rule: plain SGD (used here), momentum, **Adam** (used by most LLMs) |
| Inference | using the trained model to predict; no learning happens |
| Fine-tuning | continuing training of an existing model on your own data (Lesson 1, LoRA) |

### B5. From this network to an LLM

| This script | A large language model |
|---|---|
| 2 numbers in | a sequence of tokens, each turned into a vector (embedding) |
| 1 hidden layer, tanh | dozens of transformer blocks: self-attention + feed-forward (ReLU/GELU-type) |
| sigmoid output: probability of class 1 | softmax over the whole vocabulary: probability of the next token |
| binary cross-entropy | cross-entropy on the next token |
| plain gradient descent, 4 examples | Adam, trillions of tokens, thousands of GPUs |
| 17 parameters | billions of parameters |

The loop in B3 is the same. Continue with [04 Build an LLM from scratch](../04_Build-LLM-From-Scratch/README.md), or [12 Tiny LLM Agent](../12_Tiny_LLM_Agent/), to see a
transformer built the same way.

---

## Part C. Run it

Pick one of the three ways: VS Code, Visual Studio, or a plain terminal. All three need
**Python 3.10 or newer** (on Windows, install from python.org and tick **"Add python.exe to PATH"**).

### C1. In VS Code (Windows, Linux or Mac)

The folder already contains [.vscode/launch.json](.vscode/launch.json) (5 ready-made run
configurations) and [.vscode/settings.json](.vscode/settings.json) (uses a local `.venv` and pytest).

1. Install **VS Code** and the **Python** extension from Microsoft. It brings the Python Debugger (debugpy) and Pylance.
2. **File → Open Folder…** → choose `11_AI-Agents\03_AI-Basics-Neural-Networks`. Open this folder itself, not the repo root, so the `.vscode` files are used.
3. Open a terminal (**Terminal → New Terminal**) and create a virtual environment:

   ```powershell
   # Windows (PowerShell)
   python -m venv .venv
   .venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   pip install -r requirements.txt
   ```

   ```bash
   # Linux / Mac / your Ubuntu VM
   python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
   ```

4. **Ctrl+Shift+P → "Python: Select Interpreter"** → choose the one in `.venv`.
   On Linux, also change `python.defaultInterpreterPath` in `settings.json` to `.venv/bin/python`.
5. Run it:
   - **Quick run:** open `nn_from_scratch.py` and click the ▷ button at the top right.
   - **With a configuration:** **Run and Debug** (Ctrl+Shift+D) → choose *Train XOR + explain one example* (or one of the experiments) → **F5**.
6. **Step through the learning (recommended):**
   - Put a breakpoint (click left of the line number) on `net.step(a.lr)` inside the training loop.
   - Press F5, and watch `net.W1`, `net.dW1` and `loss` in the **Variables** panel.
   - Press **F5** again to see the weights change by one gradient step.
7. **Tests:** open the **Testing** panel (flask icon) → **Run All Tests**, or choose the *Run tests (pytest)* configuration.

### C2. In Visual Studio 2022 / 2026 (Windows)

1. **Install the Python workload first (required).** **Visual Studio Installer** → **Modify** → tick **Python development** → **Modify**.
   Without it, Visual Studio says *"The selected file cannot be opened as a solution or project"*.
2. Choose one of two ways to open the code:

   **Option A, solution file (easiest):** **File → Open → Project/Solution…** → select
   [AI-Basics-Neural-Networks.sln](AI-Basics-Neural-Networks.sln). Open the `.sln`, not the `.pyproj`.

   - It starts `nn_from_scratch.py` with `--explain`.
   - To change the arguments, go to **Project → Properties → Debug → Script Arguments**, for example `--hidden 1` or `--seed 0`.
   - If the project shows *(incompatible)*, right-click it → **Install missing features**.

   **Option B, open folder:** **File → Open → Folder…** → choose this folder → in **Solution Explorer**, right-click
   `nn_from_scratch.py` → **Set as Startup Item**.

3. Create the environment:
   - In **Solution Explorer**, right-click **Python Environments** → **Add Environment…** → **Virtual environment**.
   - Set the location to `.venv` and the requirements file to `requirements.txt` → **Create**.
4. Press **F5** (debug) or **Ctrl+F5** (run without debugging). The output appears in a console window.
5. **Debugging:** set a breakpoint on `net.step(a.lr)`, press F5, and inspect `net.W1` and `net.dW1` in the **Locals** / **Watch** windows. **F10** steps over a line, **F11** steps into `backward()`.
6. **Tests:** **Test → Test Explorer** → **Run All**. The project is set to use pytest on the `tests` folder.

### C3. In a terminal

```bash
cd 11_AI-Agents/03_AI-Basics-Neural-Networks
pip install -r requirements.txt
python3 nn_from_scratch.py --explain      # trains on XOR and walks through one example by hand
python3 -m pytest -q                      # 3 tests
```

On Windows, use `python` instead of `python3`.

What a run looks like (default settings):

```text
Network 2 -> 4 (tanh) -> 1 (sigmoid), 17 trainable parameters
Gradient check (should be < 1e-6): 5.98e-09
epoch   loss     predictions for [00, 01, 10, 11]
    0   0.6712   [0.5   0.659 0.464 0.554]
  300   0.0215   [0.005 0.977 0.976 0.033]
 3000   0.0016   [0.    0.998 0.998 0.003]
Final accuracy: 100%  (target [0, 1, 1, 0], got [0 1 1 0])
```

- The **gradient check** compares backpropagation with a slow numerical estimate. A tiny number means the calculus in `backward()` is right.
- The loss falls and the predictions move towards 0, 1, 1, 0: the network has learned XOR.

### Experiments (each teaches one idea)

| Try | What you'll see | Lesson |
|---|---|---|
| `--hidden 1` | stuck at 50 to 75 % | one hidden neuron can't bend the boundary enough: capacity matters |
| `--seed 0` | stuck at 50 %, loss stops near 0.35 | a **local minimum**: random starting weights matter; that's why we use several seeds |
| `--lr 0.01` | loss falls very slowly | learning rate too small |
| `--lr 20` | loss jumps around | learning rate too large: it overshoots the minimum |
| `--hidden 16 --epochs 500` | solves it faster | more capacity, fewer steps |
| Replace `np.tanh` with ReLU (and its derivative) | still learns; may need another seed | activations are interchangeable parts |

Then, as exercises: add a second hidden layer; add mini-batches; train on the
[scikit-learn "moons"](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.make_moons.html)
dataset with a train/test split; plot the loss curve with matplotlib into `reports/figures/`.

## References

- 3Blue1Brown, "Neural networks" video series (visual explanation of B1 to B3): https://www.3blue1brown.com/topics/neural-networks
- Michael Nielsen, *Neural Networks and Deep Learning* (free online book): http://neuralnetworksanddeeplearning.com/
- Andrej Karpathy, "Neural Networks: Zero to Hero" (micrograd → GPT): https://karpathy.ai/zero-to-hero.html
- Goodfellow, Bengio, Courville, *Deep Learning*, chapter 6 (free online): https://www.deeplearningbook.org/
- Cookiecutter Data Science (project layout): https://cookiecutter-data-science.drivendata.org/
- The [Reading list](../Basics.md) in this folder.
