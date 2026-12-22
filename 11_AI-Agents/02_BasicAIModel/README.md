# 02 Basic AI model: 5 sentences, tokens, training and inference, line by line

> [!WARNING]
> **Heads-up: how this content was made.** This project was written **with the help of Claude** (Anthropic's AI assistant). The code was run, its 12 tests pass (they cover both versions, and compile and check the C files), and every output on this page is copied from a real run. The C version compiles without warnings with GCC and Clang (`-Wall -Wextra -Wpedantic -Wconversion`) and for Windows with MinGW, and is clean under AddressSanitizer and UndefinedBehaviorSanitizer.

[← AI agents](../README.md) · No technical background? Read [AI explained simply](../AI-Explained-Simply.md) first · Before: [01 Python for beginners](../01_Python-For-Beginners/README.md) · Next: [03 AI basics: neural networks](../03_AI-Basics-Neural-Networks/README.md)

**What you build:** the smallest possible language model. It reads **5 short sentences** and learns **which word comes next**. Then it writes new sentences on its own.

- It's **pure Python**: no NumPy, no PyTorch, **nothing to install**, and it runs in 0.2 seconds.
- The **same model in C**, `basic_model.c`, sits next to it: same sections, same printed story, a comment on every line. If you know C better than Python, read the C file first. See [the C version](#the-c-version-basic_modelc).
- It has 176 numbers (parameters); the 2-sentence version has 56. [Where these numbers come from](PARAMETERS.md).
- It uses the same steps as ChatGPT or Claude, just tiny.

## Two versions: 2 sentences (short) or 5 sentences (full)

Both versions use **exactly the same code**; only the training sentences, the number of values per word, and the numbers in the comments differ. **Short on time? Start with 2 sentences:** every printed table has 7 lines instead of 11, and you can follow one training step with pen and paper.

| | **2 sentences** (short) | **5 sentences** (full) |
|---|---|---|
| Sentences | "the car needs oil", "the driver checks the oil" | the 5 sentences in section 1 below |
| Words in the vocabulary | 7 | 11 |
| Training pairs | 9 | 24 |
| Numbers per word (`--dim`) | 4 | 8 |
| Parameters | 56 | 176 |
| Best possible loss → reached | 0.366 → 0.372 | 0.751 → 0.768 |
| After "the" it learns | car 33%, driver 33%, oil 33% | car 38%, driver 25%, engine 25%, oil 12% |
| Python file | `basic_model_2sentence.py` | `basic_model.py` |
| C file | `basic_model_2sentence.c` | `basic_model.c` |
| Visual Studio, Python | `basic-ai-model-py-2Sentence.sln` | `basic-ai-model-py-5Sentence.sln` |
| Visual Studio, C | `basic-model-c-2Sentence.sln` | `basic-model-c-5Sentence.sln` |

**Real output of the 2-sentence version (Python), part 6:**

```text
   after 'the': oil 34%, car 33%, driver 33%, needs 0%
   after 'car': needs 100%, checks 0%, the 0%, driver 0%
   after 'checks': the 100%, needs 0%, <end> 0%, checks 0%
   after 'oil': <end> 100%, checks 0%, the 0%, oil 0%

   greedy (always the top word):   the oil
   sampled (dice roll, seed  1):   the car needs oil
   sampled (dice roll, seed  9):   the driver checks the oil
   sampled (dice roll, seed 10):   the driver checks the car needs oil
   sampled (dice roll, seed 11):   the driver checks the driver checks the car needs oil
```

**What these lines show:**
- Where the data allows only one next word (after "car", "checks" or "oil"), the model is 100% sure.
- After "the" it splits evenly over the three words it has seen.
- With only 2 sentences it already **invents** new ones: "the driver checks the car needs oil" was never in the data.
- The rest of this page walks through the 5-sentence version. Every explanation applies to both.

| Step | In this project | In a real LLM |
|---|---|---|
| Data | 5 sentences | Trillions of words |
| Tokens | 11 words | 50,000–250,000 word pieces |
| Model | 2 tables of numbers (176 parameters) | Dozens of transformer layers (billions of parameters) |
| Training | 300 passes, adjusting the numbers | Weeks on thousands of GPUs, same idea |
| Inference | Predict the next word, pick one, repeat | Exactly the same |

## Run it

```bash
cd 11_AI-Agents/02_BasicAIModel
python basic_model_2sentence.py              # SHORT version: 2 sentences, the whole story
python basic_model_2sentence.py --explain    # SHORT version: one training step, every number
python basic_model.py              # full version: 5 sentences, the whole story, printed in 6 sections
python basic_model.py --explain    # full version: ONE training step with every number shown
python test_basic_model.py         # 11 passed (no pytest needed)
```

The C version:

```bash
gcc -std=c99 -O2 -Wall -o basic_model_2sentence basic_model_2sentence.c -lm   # SHORT version
./basic_model_2sentence
gcc -std=c99 -O2 -Wall -o basic_model basic_model.c -lm   # full version (Linux / Ubuntu VM / WSL)
./basic_model                      # the same 6-part story
./basic_model --explain            # the same single step, every number printed
```

**Visual Studio, Python:** open `basic-ai-model-py-2Sentence.sln` (short) or `basic-ai-model-py-5Sentence.sln` (full) and press **Ctrl+F5**. They need no environment and no packages, because they use only Python's standard library.

**VS Code:** use **Run and Debug** and pick "whole story" or "one step explained". For C, use **Terminal → Run Task → run C version** (needs gcc).

**Visual Studio, C version:** open `basic-model-c-2Sentence.sln` (short) or `basic-model-c-5Sentence.sln` (full) and press **Ctrl+F5**. It needs the **Desktop development with C++** workload, which also builds C. For the single-step view, set **Project → Properties → Debugging → Command Arguments** to `--explain`.

## The whole picture

```mermaid
flowchart LR
    S["1 Data<br/>5 sentences"] --> T["2 Tokens<br/>words to ids<br/>the = 10, car = 2 ..."]
    T --> P["3 Pairs<br/>the to car, car to starts ...<br/>24 examples"]
    P --> TR["5 Training<br/>300 passes:<br/>predict, measure error,<br/>adjust numbers"]
    M["4 Model<br/>E: 11 x 8 numbers<br/>W: 8 x 11 numbers<br/>(start random)"] --> TR
    TR --> MT["Trained model<br/>same 176 numbers,<br/>now useful"]
    MT --> I["6 Inference<br/>after 'the':<br/>car 38%, driver 25% ..."]
    I --> G["Generate<br/>'the car needs a key'"]
```

## Logic flow: every function, loop and decision

The whole program on one page, with every loop and every decision in the order the code runs them. It is drawn from `basic_model.c`; `basic_model.py` follows exactly the same logic, with the same function names.

How to read it:
- Diamonds are decisions: `if` statements and loop conditions.
- An arrow back to a diamond is a loop.
- Colours: purple = data preparation (sections 1–3), green = model and training (4–5), red = inference (6), grey = control (`main`, `--explain`).

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 330, "nodeSpacing": 30, "rankSpacing": 40}}}%%
flowchart TD
    START(["main(argc, argv)"]) --> ARGS["Read options<br/>--epochs 300 · --lr 0.3 · --dim 8 · --explain"]
    ARGS --> OK{"dim 1..64 and<br/>epochs ≥ 1?"}
    OK -- no --> ERR(["print error, return 1"])
    OK -- yes --> EXP{"--explain?"}
    EXP -- yes --> X1

    subgraph EXPLAIN["explain_one_step(): one step on 'the → car'"]
        X1["build_vocab(), init_model(dim 8, seed 42)"] --> X2["forward(the): print E row, logits, probs"]
        X2 --> X3["print loss = −log P(car) and gradient p − 1"]
        X3 --> X4["train_step(the, car, lr 0.3)"]
        X4 --> X5["forward again: print P(car) before → after"]
    end
    X5 --> DONE

    EXP -- no --> S1
    subgraph DATA["1-3 Data → tokens → pairs"]
        S1["print the 5 SENTENCES"] --> V1
        subgraph BV["build_vocab()"]
            V1{"next sentence?"} -- yes --> V2["tokenize(): lower-case, strtok at spaces, add &lt;end&gt;"]
            V2 --> V3{"token already in vocab?<br/>(stoi() with strcmp)"}
            V3 -- no --> V4["append to vocab[V++]"]
            V3 -- yes --> V1
            V4 --> V1
            V1 -- no --> V5["qsort vocab alphabetically<br/>0=&lt;end&gt; … 10=the"]
        end
        V5 --> P1
        subgraph MP["make_pairs()"]
            P1["for each sentence: ids = stoi(each token)"] --> P2["for t = 0 … n−2:<br/>pairs[k] = (ids[t], ids[t+1])"]
            P2 --> P3["24 pairs"]
        end
    end

    P3 --> M1
    subgraph MODEL["4 Model"]
        M1["init_model(): rng_seed(42)<br/>E[11][8] and W[8][11] = rng_gauss(0, 0.5)"] --> M2["print_top('the'): random guesses"]
    end

    M2 --> T0
    subgraph TRAIN["5 train(): learning"]
        T0["print ln(V) = 2.398 and best_possible_loss() = 0.751"] --> T1{"epoch ≤ epochs?"}
        T1 -- yes --> T2["step_lr = lr · (1 − 0.97 · (epoch−1)/epochs)"]
        T2 --> T3["shuffle order[] (Fisher-Yates)"]
        T3 --> T4{"next pair (cur, tgt)?"}
        T4 -- yes --> F1["forward(cur): logits[j] = Σ E[cur][d]·W[d][j]<br/>probs = softmax(logits)"]
        F1 --> F2["loss = −log max(probs[tgt], 1e−12)"]
        F2 --> F3["dlogits = probs; dlogits[tgt] −= 1"]
        F3 --> F4["de[d] = Σ W[d][j]·dlogits[j]"]
        F4 --> F5["W[d][j] −= step_lr · E[cur][d] · dlogits[j]"]
        F5 --> F6["E[cur][d] −= step_lr · de[d]"]
        F6 --> T4
        T4 -- "no (24 done)" --> T5["avg = total loss / 24"]
        T5 --> T6{"epoch 1 or<br/>multiple of 50?"}
        T6 -- yes --> T7["print epoch, step_lr, avg"]
        T6 -- no --> T1
        T7 --> T1
    end

    T1 -- "no (300 done)" --> I1
    subgraph INFER["6 Inference"]
        I1["for 'the', 'car', 'needs', 'oil':<br/>forward → sort ids by probability → print top 4"] --> G0
        subgraph GEN["generate(start 'the', max 10 words)"]
            G0["sentence = 'the', current = stoi('the')"] --> G1{"words &lt; 10?"}
            G1 -- yes --> G2["forward(current) → logits ÷ temperature → softmax"]
            G2 --> G3{"greedy?"}
            G3 -- yes --> G4["current = id with the highest probability"]
            G3 -- no --> G5["u = rng_uniform(); add up probs until the sum passes u"]
            G4 --> G6{"vocab[current] == &lt;end&gt;?"}
            G5 --> G6
            G6 -- no --> G7["append the word to the sentence"]
            G7 --> G1
            G6 -- yes --> G8(["return the sentence"])
            G1 -- no --> G8
        end
        G8 --> G9["print 1 greedy sentence, then 4 sampled<br/>(dice seeds 0, 1, 2, 3)"]
    end
    G9 --> DONE(["return 0"])

    classDef data fill:#EEEDFE,stroke:#534AB7,color:#26215C
    classDef model fill:#E1F5EE,stroke:#0F6E56,color:#04342C
    classDef infer fill:#FAECE7,stroke:#993C1D,color:#4A1B0C
    classDef ctrl fill:#EFEFEF,stroke:#5E5E5E,color:#2C2C2C
    class S1,V1,V2,V3,V4,V5,P1,P2,P3 data
    class M1,M2,T0,T1,T2,T3,T4,T5,T6,T7,F1,F2,F3,F4,F5,F6 model
    class I1,G0,G1,G2,G3,G4,G5,G6,G7,G8,G9 infer
    class START,ARGS,OK,ERR,EXP,DONE,X1,X2,X3,X4,X5 ctrl
```

The same diagram as a picture, for Visual Studio or offline: [logic_flow.png](logic_flow.png). Its source is [logic_flow.mmd](logic_flow.mmd); paste it into [mermaid.live](https://mermaid.live) to change it.

**Where to look in the code:**

| Part of the diagram | C (`basic_model.c`) | Python (`basic_model.py`) |
|---|---|---|
| Options and checks | `main()` | `argparse` block at the bottom |
| `build_vocab()` loop | `build_vocab()`, `tokenize()`, `stoi()`, `qsort` | `build_vocab()`, `tokenize()`, the `stoi` dictionary |
| `make_pairs()` | `make_pairs()` | `make_pairs()` with `zip(ids, ids[1:])` |
| Model | `Model` struct, `init_model()` | `init_model()` returns a dictionary |
| Training loop (epochs, shuffle, 24 steps) | `train()` | `train()` |
| The 6 boxes inside "next pair" | `train_step()` | `train_step()` |
| Inference and generation loop | `print_top()`, `next_word_table()`, `generate()` | `next_word_table()`, `generate()` |
| `--explain` branch | `explain_one_step()` | `explain_one_step()` |

---

## 1. Data: the 5 sentences

```python
SENTENCES = [
    "the car starts the engine",
    "the engine needs oil",
    "the driver checks the oil",
    "the car needs a key",
    "the driver starts the car",
]
END = "<end>"
```

| Line | What it means |
|---|---|
| `SENTENCES = [...]` | **All the model will ever know.** A real LLM reads trillions of words; this one reads 5 sentences. Anything not in here, it can't learn. |
| The words were chosen on purpose | `the` is followed by 4 different words, and `needs` by 2. So the model must learn **probabilities**, not one fixed answer. That's how real LLMs work too. |
| `END = "<end>"` | A **special token** meaning "the sentence stops here". Without it the model would never know when to stop writing. Real LLMs have the same thing (an end-of-text token). |

## 2. Tokens: text to numbers

A computer can't do maths on words, so every word gets a number: its **token id**.

```python
def tokenize(sentence):
    return sentence.lower().split() + [END]

def build_vocab(sentences):
    vocab = sorted({tok for s in sentences for tok in tokenize(s)})
    stoi = {tok: i for i, tok in enumerate(vocab)}
    return vocab, stoi
```

| Line | What it means |
|---|---|
| `sentence.lower()` | `The` and `the` become the same token |
| `.split()` | Cut at spaces: `"the car starts"` becomes `["the", "car", "starts"]`. This is a **word tokenizer**. Real LLMs cut words into smaller **pieces** (BPE), so they can also handle words they've never seen; you build one in [04](../04_Build-LLM-From-Scratch/README.md). |
| `+ [END]` | Add the stop token at the end of every sentence |
| `{tok for s in ... for tok in ...}` | A **set**: every distinct token, once |
| `sorted(...)` | Put them in a fixed order, so the ids are the same on every run |
| `stoi = {tok: i ...}` | "String to id": a lookup table, `stoi["the"]` gives `10` |

**Real output:**

```text
vocabulary: 0=<end>  1=a  2=car  3=checks  4=driver  5=engine  6=key  7=needs  8=oil  9=starts  10=the
'the car starts the engine' -> ['the', 'car', 'starts', 'the', 'engine', '<end>'] -> [10, 2, 9, 10, 5, 0]
```

So the model never sees "car". It only sees `2`.

## 3. Training examples: (word → next word) pairs

```python
def make_pairs(sentences, stoi):
    pairs = []
    for s in sentences:
        ids = [stoi[t] for t in tokenize(s)]
        for current, nxt in zip(ids, ids[1:]):
            pairs.append((current, nxt))
    return pairs
```

| Line | What it means |
|---|---|
| `ids = [stoi[t] for t in tokenize(s)]` | One sentence as token ids: `[10, 2, 9, 10, 5, 0]` |
| `zip(ids, ids[1:])` | Pair each id with the one after it: (10,2), (2,9), (9,10), (10,5), (5,0) |
| `pairs.append((current, nxt))` | Each pair is one **training example**: "given this word, the right answer is that word" |

**Real output:** `24 pairs`, starting `the -> car, car -> starts, starts -> the, the -> engine, engine -> <end>, ...`

This is called **self-supervised** learning: the text itself contains the answers, so nobody has to label anything. That's why LLMs can learn from so much text.

## 4. The model: two tables of numbers

```python
def init_model(vocab_size, dim, seed=42):
    rnd = random.Random(seed)
    E = [[rnd.gauss(0, 0.5) for _ in range(dim)] for _ in range(vocab_size)]   # 11 x 8
    W = [[rnd.gauss(0, 0.5) for _ in range(vocab_size)] for _ in range(dim)]   # 8 x 11
    return {"E": E, "W": W, "dim": dim, "V": vocab_size}
```

| Line | What it means |
|---|---|
| `random.Random(seed)` | A random-number generator with a fixed start, so every run gives the same result (easy to compare) |
| `E = [...]` | The **embedding table**: one row of 8 numbers for each of the 11 tokens. The row is the model's "idea" of that word. At the start the rows are random; training moves words that behave alike (e.g. `engine` and `oil`, both followed by `needs` or `<end>`) closer together. |
| `W = [...]` | The **output weights**: turn the 8 numbers of a word into **one score for each of the 11 possible next words** |
| `rnd.gauss(0, 0.5)` | Small random starting values. If all numbers started equal, they would all change in the same way and never learn different things. |
| Parameters | 11 × 8 + 8 × 11 = **176 numbers**. "Training a model" means finding good values for these numbers. GPT-sized models have billions of them. See [where the parameters come from](PARAMETERS.md). |

### Forward pass: how the model makes a prediction

```python
def softmax(scores):
    top = max(scores)
    exps = [math.exp(s - top) for s in scores]
    total = sum(exps)
    return [x / total for x in exps]

def forward(model, token_id):
    e = model["E"][token_id]
    logits = [sum(e[d] * model["W"][d][j] for d in range(model["dim"])) for j in range(model["V"])]
    probs = softmax(logits)
    return e, logits, probs
```

```mermaid
flowchart LR
    ID["token id 10<br/>('the')"] -->|"A: look up<br/>row 10 of E"| EV["embedding<br/>8 numbers"]
    EV -->|"B: multiply<br/>by W"| LG["11 scores (logits)<br/>one per word"]
    LG -->|"C: softmax"| PR["11 probabilities<br/>add up to 100%"]
    PR --> OUT["car 38%<br/>driver 25%<br/>engine 25%<br/>oil 12% ..."]
```

| Line | What it means |
|---|---|
| `e = model["E"][token_id]` | **Step A, embedding lookup:** take the word's row of 8 numbers |
| `logits = [sum(e[d] * W[d][j] ...)]` | **Step B, scoring:** for each possible next word `j`, multiply the 8 numbers by that word's column in `W` and add them up. A higher score means the model thinks that word is more likely. These raw scores are called **logits**. |
| `top = max(scores)` / `s - top` | A safety trick: subtracting the biggest score doesn't change the result, but stops `exp()` from overflowing |
| `math.exp(...)` | Makes every score positive; bigger scores grow much bigger |
| `x / total` | Divide by the sum, so everything adds up to 1 (100%). This is **softmax**: scores become **probabilities**. |

This function **is inference**. A real LLM does exactly A → B → C, with many transformer layers between A and B, so that it can look at **all** earlier words, not just the last one.

## 5. Training: make the right next word more likely

### One step (see it with `python basic_model.py --explain`)

```python
def train_step(model, current, target, lr):
    e, logits, probs = forward(model, current)
    loss = -math.log(max(probs[target], 1e-12))
    dlogits = probs[:]
    dlogits[target] -= 1.0
    de = [sum(model["W"][d][j] * dlogits[j] for j in range(model["V"])) for d in range(model["dim"])]
    for d in range(model["dim"]):
        for j in range(model["V"]):
            model["W"][d][j] -= lr * e[d] * dlogits[j]
    for d in range(model["dim"]):
        model["E"][current][d] -= lr * de[d]
    return loss
```

| Line | What it means |
|---|---|
| `forward(model, current)` | First, **predict** as in inference |
| `loss = -math.log(probs[target])` | **Measure the error** (cross-entropy loss). If the model gave the right word 100%, the loss is −ln(1) = 0. If it gave 10%, the loss is −ln(0.1) = 2.3. Lower is better. `max(..., 1e-12)` only prevents `log(0)` if training goes badly wrong. |
| `dlogits = probs[:]` then `dlogits[target] -= 1` | **The gradient of each score**: how the loss changes if that score goes up. For the right word it is *probability − 1* (negative: "raise this score"). For every other word it is *probability* (positive: "lower this score"). This simple formula is the result of the calculus for softmax + cross-entropy. |
| `de = [...]` | **Backpropagation:** pass that gradient back through `W`, to find how each of the word's 8 embedding numbers should change |
| `W[d][j] -= lr * e[d] * dlogits[j]` | **Gradient descent:** move every weight a small step **against** its gradient. `lr` (learning rate) is the step size. |
| `E[current][d] -= lr * de[d]` | Update the embedding of the current word in the same way |
| `return loss` | So training can report how well it's doing |

**Real output of `--explain`** (the very first step, on the example `the → car`):

```text
C. softmax -> probabilities:   car: 8.6%   <- correct answer   (the 11 words all get 3–19%: random guessing)
D. loss = -ln(P(car)) = -ln(0.086) = 2.456
E. gradient of the scores = probabilities, minus 1 at the correct word:
      <end> +0.094, a +0.113, car -0.914, checks +0.060, driver +0.029, ...
F. after one update (learning rate 0.3): P(car | the) went from 8.6% to 21.7%
```

One step raised "car after the" from 8.6% to 21.7%. **Training is just this step, repeated.**

### The training loop

```python
def train(model, pairs, epochs, lr, seed=0, log_every=50, log=print):
    rnd = random.Random(seed)
    order = pairs[:]
    history = []
    for epoch in range(1, epochs + 1):
        step_lr = lr * (1 - 0.97 * (epoch - 1) / epochs)
        rnd.shuffle(order)
        avg = sum(train_step(model, c, t, step_lr) for c, t in order) / len(order)
        history.append(avg)
        ...
    return history
```

```mermaid
flowchart LR
    A["Take one pair<br/>(the, car)"] --> B["Forward:<br/>predict probabilities"]
    B --> C["Loss:<br/>how wrong?"]
    C --> D["Backward:<br/>gradient of every weight"]
    D --> E["Update:<br/>weight -= lr x gradient"]
    E -->|"next pair<br/>(24 per epoch)"| A
    E -->|"after 300 epochs"| F([Trained model])
```

| Line | What it means |
|---|---|
| `for epoch in range(...)` | An **epoch** is one pass over all 24 examples. We do 300. |
| `step_lr = lr * (1 - 0.97 * ...)` | **Learning-rate decay:** big steps at first (0.3), tiny steps at the end (0.009). Without it the numbers keep jumping around the best values and never settle. Try it in experiment 6. |
| `rnd.shuffle(order)` | A different order of examples in each epoch, so the model doesn't learn the order itself |
| `sum(train_step(...)) / len(order)` | Train on every pair, and average the losses so we can watch progress |

**Real output:**

```text
a random guess has loss ln(11) = 2.398; the best possible on this data is 0.751
  epoch    1   learning rate 0.300   average loss 2.400
  epoch   50   learning rate 0.252   average loss 0.966
  epoch  150   learning rate 0.155   average loss 0.887
  epoch  300   learning rate 0.010   average loss 0.768
```

**Why the loss can't reach 0:** after `the`, the next word is `car` 3 times, `driver` 2, `engine` 2 and `oil` once. No model can know which one is coming. The **best possible** loss is 0.751: `best_possible_loss()` calculates it from those counts. The model gets to 0.768, almost the best possible.

## 6. Inference: use the trained model

```python
def generate(model, vocab, stoi, start="the", max_words=10, greedy=True, temperature=1.0, seed=0):
    rnd = random.Random(seed)
    words = [start]
    current = stoi[start]
    for _ in range(max_words):
        _, logits, _ = forward(model, current)
        probs = softmax([z / temperature for z in logits])
        if greedy:
            current = max(range(len(probs)), key=lambda j: probs[j])
        else:
            current = rnd.choices(range(len(probs)), weights=probs)[0]
        if vocab[current] == END:
            break
        words.append(vocab[current])
    return " ".join(words)
```

```mermaid
flowchart LR
    S(["start: 'the'"]) --> F["forward:<br/>probabilities for<br/>the next word"]
    F --> P{"pick a word"}
    P -->|"greedy: highest"| W["append the word"]
    P -->|"sample: roll a dice<br/>weighted by probability"| W
    W -->|"not <end>:<br/>feed it back in"| F
    W -->|"<end> or max_words"| O(["sentence"])
```

| Line | What it means |
|---|---|
| `forward(model, current)` | Predict the next word from the current word: inference |
| `z / temperature` | **Temperature:** dividing the scores by a number below 1 makes the top word even more likely (safe, repetitive); above 1, the choice gets flatter (creative, odd) |
| `greedy` → `max(...)` | Always take the most likely word: the same answer every time |
| `rnd.choices(..., weights=probs)` | **Sampling:** roll a dice where each word's chance is its probability. That's why chatbots give different answers to the same question. |
| `if vocab[current] == END: break` | Stop when the model predicts the end token |
| `words.append(...)` and the loop | **Autoregressive generation:** the word it just wrote becomes the input for the next prediction. LLMs write exactly like this, one token at a time. |

**Real output:**

```text
after 'the':   car 38%, driver 25%, engine 25%, oil 12%     <- the real counts are 3/8, 2/8, 2/8, 1/8
after 'car':   <end> 34%, needs 33%, starts 32%, checks 1%  <- three equal choices in the data
after 'needs': a 50%, oil 49%, car 1%, driver 1%
after 'oil':   <end> 100%

greedy (always the top word):   the car
sampled (dice roll, seed 0):    the engine needs a key
sampled (dice roll, seed 1):    the car starts the car needs a key
sampled (dice roll, seed 3):    the car needs a key
```

**What this teaches:**
- **The model learned statistics, not facts.** Its probabilities match how often each word followed in the data.
- **It invents.** "the car starts the car needs a key" and "the engine needs a key" are **not** in the 5 sentences. Every *pair* of neighbouring words was seen, but the whole sentence is new. That's the root of **hallucination**: fluent, plausible, possibly false.
- **It has no memory.** It only looks at the **last word**. After "the car starts the car ..." it has forgotten how the sentence began. Real LLMs fix this with **attention**, which looks at all earlier tokens; you build that in [04](../04_Build-LLM-From-Scratch/README.md).
- **Greedy stops early.** After "car", `<end>` (34%) just beats `needs` (33%), so the greedy sentence is only "the car". Sampling gives more variety.

## Experiments: change one thing, predict, run, fill in

Run `python basic_model.py` with the option shown, or edit the line named. Write your guess first, then the actual result.

| # | Change | Expectation (what and why) | Actual (fill in) | What I learned |
|---|---|---|---|---|
| 0 | Baseline: `python basic_model.py` | Final loss about 0.77; "after the": car 38%, driver 25%, engine 25%, oil 12% | | |
| 1 | `--dim 1` (1 number per word) | **Worse** (loss about 1.25): one number can't describe 11 words well. Too small a model. | | |
| 2 | `--dim 2` | Almost as good as 8 (about 0.78): this tiny problem needs very few numbers | | |
| 3 | `--epochs 10` | Stops early: loss about 0.89, probabilities roughly right but not settled | | |
| 4 | `--lr 3.0` | **Training explodes:** the loss becomes huge, then `nan` (not a number). Too big a step. | | |
| 5 | `--lr 0.01` | Learns slowly; ends higher (about 0.83) after 300 epochs | | |
| 6 | In `train()`, change `step_lr = lr * (1 - 0.97 * ...)` to `step_lr = lr` (no decay) | The loss keeps jumping around (about 0.94–0.96 at the end, against 0.77 with decay). The probabilities are less exact: "after car" becomes about 46% / 34% / 17% instead of an even three-way split. | | |
| 7 | Add a 6th sentence: `"the driver checks the battery"` | The vocabulary grows to 12. After "the", `battery` appears at about 10% and `driver` rises to about 30%. **New data, new knowledge.** | | |
| 8 | In `generate`, try `temperature=0.3` and then `2.0` (sampled) | At 0.3: mostly safe sentences such as "the car needs a key". At 2.0: odd ones such as "the car starts the car needs car needs oil". | | |
| 9 | Start from another word: `generate(..., start="driver")` | Greedy gives "driver starts the car" | | |
| 10 | Change `seed=42` in `init_model` | Different random start; the final probabilities are almost the same. The data decides the result, not the starting point. | | |

## The C version (`basic_model.c`)

The same model, written in C99 with only the standard library. The sections, function names and printed story are the same as in Python, and every line has a comment. If you're more at home in C, read it first, then compare.

### The same lines, side by side

| What | Python (`basic_model.py`) | C (`basic_model.c`) |
|---|---|---|
| The model | `{"E": E, "W": W, ...}` (lists of lists) | `typedef struct { double E[32][64]; double W[64][32]; int dim, V; } Model;` (fixed arrays) |
| Tokenize | `sentence.lower().split() + [END]` | `tolower()` in a loop, `strtok(buf, " ")`, `strcpy(tokens[n++], END)` |
| Word → id | `stoi["the"]` (dictionary) | `stoi("the")`: a loop with `strcmp` |
| Score every next word | `[sum(e[d] * W[d][j] for d in ...) for j in ...]` | two nested `for` loops: `logits[j] += e[d] * m->W[d][j];` |
| Softmax | `[math.exp(s - top) for s in scores]`, then divide | `out[i] = exp(scores[i] - top); total += out[i];`, then divide |
| Gradient | `dlogits = probs[:]; dlogits[target] -= 1.0` | copy loop, then `dlogits[target] -= 1.0;` |
| Update | `model["W"][d][j] -= lr * e[d] * dlogits[j]` | `m->W[d][j] -= lr * e[d] * dlogits[j];` (identical maths) |
| Shuffle | `rnd.shuffle(order)` | Fisher–Yates loop with `rng_uniform()` |
| Sampling | `rnd.choices(range(V), weights=probs)` | draw `u` in [0, 1), add up `probs[j]` until the total passes `u` |
| Random numbers | `random.Random(seed)`, `rnd.gauss(0, 0.5)` | a small **xorshift64\*** generator, plus the Box–Muller formula for the bell curve |

### Differences you will notice

- **Different random numbers.** C can't reproduce Python's random generator, so the starting weights differ. Before training, the C model guesses "a 21%" after "the", and the Python model guesses "starts 19%". After training, **both learn the same probabilities**, because the data decides the result, not the start. The 8th test checks exactly this.
- **Fixed sizes.** C needs array sizes in advance (`MAX_TOKENS 32`, `MAX_DIM 64`, `MAX_PAIRS 128`). `main()` refuses `--dim` above 64, so the arrays can't overflow.
- **Memory.** The whole model is 176 `double`s, 1,408 bytes; the arrays reserve about 32 KB. That is how a model ends up on an ECU or a microcontroller: fixed arrays, no heap allocation.

### Real output of the C version (parts 5 and 6)

```text
   a random guess has loss ln(11) = 2.398; the best possible on this data is 0.751
  epoch    1   learning rate 0.300   average loss 2.544
  epoch  300   learning rate 0.010   average loss 0.768

   after 'the': car 38%, engine 25%, driver 25%, oil 12%
   after 'car': needs 34%, <end> 33%, starts 32%, checks 1%
   after 'needs': a 50%, oil 48%, car 1%, engine 0%

   greedy (always the top word):   the car needs a key
   sampled (dice roll, seed 0):    the driver checks the driver checks the car needs oil
   sampled (dice roll, seed 1):    the driver starts the a key
```

**Look at "the driver starts the a key".** After "the", the model gives "a" only **0.46%**, because "the a" never occurs in the data. But a dice roll can still land on it. Sampling occasionally picks a very unlikely word, and from then on the sentence can go wrong. That's a small version of how LLMs sometimes produce nonsense.

Its single-step view (`--explain`) shows the same pattern as Python, with different starting numbers: `P(car | the)` goes from 14.8% to 38.8% in one update.

## How this grows into a real LLM

| This project | Next project | Real LLM |
|---|---|---|
| Word tokens (11) | BPE word pieces (512) in [04](../04_Build-LLM-From-Scratch/README.md) | 50k–250k pieces |
| Looks at **1** previous word | Attention over 128 tokens in [04](../04_Build-LLM-From-Scratch/README.md) | 100k–1M+ tokens |
| 1 embedding + 1 output table | Embeddings + 4 transformer blocks | Dozens of blocks |
| Gradients written by hand | PyTorch computes them (autograd) | Same |
| 5 sentences | 1.6 MB of your notes | Trillions of tokens |
| Neural network basics | [03 AI basics](../03_AI-Basics-Neural-Networks/README.md): layers, metrics, overfitting | – |

## Files

| File | What it is |
|---|---|
| `basic_model.py` | The whole model: data, tokenizer, pairs, model, training, inference. About 300 lines: **every line of code has a comment** explaining it, either at the end of the line or on the line above. |
| `logic_flow.mmd`, `logic_flow.png` | The complete logic-flow diagram (Mermaid source and picture) |
| [`PARAMETERS.md`](PARAMETERS.md), `show_parameters.py`, `parameters.svg/.png` | Where the 56 (and 176) parameters come from, and a script that prints all 56 before and after training |
| `basic_model.c` | The same model in C99, every line commented. Build with `gcc -std=c99 -O2 -o basic_model basic_model.c -lm`. |
| `basic_model_2sentence.py`, `basic_model_2sentence.c` | The SHORT version: the same code with 2 sentences and 4 numbers per word |
| `test_basic_model.py` | 12 tests: tokens, pairs, softmax, one step improves, training reaches the real probabilities, the best possible loss, generation; the 2-sentence version; the parameter count; and both C files learn the same probabilities as Python (C tests are skipped if no C compiler) |
| `basic-ai-model-py-2Sentence.sln` / `.pyproj` | Visual Studio, Python, **2 sentences** (Ctrl+F5 runs the whole story) |
| `basic-ai-model-py-5Sentence.sln` / `.pyproj` | Visual Studio, Python, **5 sentences** |
| `basic-model-c-2Sentence.sln` / `.vcxproj` | Visual Studio, C, **2 sentences** (Ctrl+F5 builds and runs it) |
| `basic-model-c-5Sentence.sln` / `.vcxproj` | Visual Studio, C, **5 sentences** |
| `.vscode/launch.json`, `.vscode/tasks.json` | VS Code: Python run configurations and C build/run tasks, for both versions |

Next: [03 AI basics: neural networks](../03_AI-Basics-Neural-Networks/README.md), with hidden layers, real data, metrics and the full project layout.
