# 04 Build an LLM from scratch

> [!WARNING]
> **Heads-up: how this content was made.** This project was written **with the help of Claude** (Anthropic's AI assistant). The code was run on a 2-core CPU with no GPU, using PyTorch 2.15. Its 6 tests pass, and the numbers below come from that run.

[← AI agents](../README.md) · Before: [02 Basic AI model](../02_BasicAIModel/README.md), [03 AI basics: neural networks](../03_AI-Basics-Neural-Networks/README.md) · Next: [05 Build an agent from scratch](../05_Build-Agent-From-Scratch/README.md)

**What you build:** a small **GPT**, the same design as GPT-2 and Llama, only tiny (0.9 million parameters). Project [02](../02_BasicAIModel/README.md) showed the idea on 5 sentences with a model that sees only the last word. Here you add what makes a real LLM: word-piece tokens, attention over 128 tokens and a transformer. You write every part yourself:

1. the tokenizer;
2. attention;
3. the transformer;
4. the training loop;
5. text generation.

It learns from **your own notes**: every Markdown file in this repository, about 1.6 million characters. After training it writes text that looks like your notes. It needs no GPU and no download apart from PyTorch.

```mermaid
flowchart LR
    MD["Your notes<br/>225 .md files"] --> T1["Step 1<br/>BPE tokenizer<br/>text to token ids"]
    T1 --> T2["Step 2<br/>data<br/>921k tokens, x/y batches"]
    T2 --> T4["Step 4<br/>train the GPT<br/>predict the next token"]
    T3["Step 3<br/>attention by hand"] -.-> M["model.py<br/>embeddings, 4 transformer<br/>blocks, output layer"]
    M --> T4
    T4 --> CK[("out/model.pt")]
    CK --> T5["Step 5<br/>generate text"]
```

**Hands-on worksheet:** [EXPERIMENTS.md](EXPERIMENTS.md): 15 changes to the LLM (layers, context, learning rate, tokenizer, removing the causal mask, ...), each with the expected result and an empty *Actual* column.

## Run it

```bash
cd 11_AI-Agents/04_Build-LLM-From-Scratch
python -m venv .venv
# Windows: .venv\Scripts\activate        Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt           # CPU-only PyTorch is enough (see the note in the file)

python step1_tokenizer.py                 # 1. watch BPE learn "the", " boot", " checks"
python step2_data.py                      # 2. your notes become 921k tokens
python step3_attention_by_hand.py         # 3. attention on 4 words, every number printed
python step4_train.py                     # 4. train: about 9 minutes on 2 cores (use --steps 300 for a quick try)
python step5_generate.py                  # 5. let it write
python -m pytest -q                       # 6 passed
```

**Visual Studio:** open `build-llm.sln` and press **F5** to run `step1_tokenizer.py`. To run another step, right-click it and choose **Set as Startup File**.

**VS Code:** open this folder, then use **Run and Debug** and pick a step.

## What each step shows (real output)

**Step 1: tokenizer.** BPE starts with the 256 possible bytes. It then merges the most frequent neighbouring pair, again and again:

```text
merge 256: b'h' + b'e' -> b'he'
merge 257: b't' + b'he' -> b'the'
merge 258: b' ' + b'the' -> b' the'
text   : 'the bootloader checks the kernel signature'  (42 bytes)
tokens : [257, 277, 267, 258, 32, 107, 268, 272, 108, 290]  (10 tokens)
pieces : ['the', ' bootloader', ' checks', ' the', ' ', 'k', 'er', 'ne', 'l', ' signature']
```

"kernel" wasn't frequent in this small sample, so it stays in pieces. Because the tokenizer starts from bytes, any text still works, including emoji and Hindi.

**Step 2: data.** On your notes, the 512-token vocabulary learns things like `'---|---|'` (Markdown tables!) and `'ecurity'`. One token is about 1.7 characters. A training example is a window of text `x`, and the target `y` is the same window shifted by one token: at every position, the answer is "the next token". Some pieces print as `�`, because one emoji or `→` is several bytes and a single token can hold just part of it. When you decode the whole sequence, the text is correct again.

**Step 3: attention by hand.** Each word scores every earlier word, the scores go through a softmax, and the word takes a weighted mix of the values. The result matches PyTorch's built-in attention exactly:

```text
   boot looks at: the=0.01  boot=0.99  ROM=0.00  checks=0.00
 checks looks at: the=0.08  boot=0.84  ROM=0.03  checks=0.06
5. same result as PyTorch's built-in attention: True
```

**Step 4: training.**
- The loss starts at **6.26**. That is ln 512, the loss of a model that picks any of the 512 tokens at random.
- After 1500 steps (about 9 minutes on 2 cores), the validation loss is **2.86**: perplexity 17.5, as if it were choosing from about 18 likely tokens.
- The train loss (2.52) is a little lower than the validation loss: the model fits the text it trained on slightly better than unseen text.
- The run writes `out/loss_curve.png` and `out/train_log.csv`.

**Step 5: generation.** From the prompt `## Secure boot` it writes:

```text
## Secure boot: Secure Boot (IFS), QCS6490/Boot, OS)

| M3 | Security |
|---|---|---|
| [Qualcomm Debug JTAG](README.md) | Programs/gram | Openerating the Dragonwing and codertificate, ECU car-SIOCs, everywher |
```

It has learned the **style** of your notes: headings, tables, links, and words like "Qualcomm", "Dragonwing" and "certificate". It hasn't learned the **facts**. That's what 0.9 M parameters and 1.6 MB of text give you.

To see the model's choices, run `--show-probs "The boot ROM"`. It prints the probability of each candidate next token, such as `' |'` at 8.4%.

## Files and the values in them

| File | What it is | Values to know |
|---|---|---|
| `config.py` | Every setting in one dataclass | `vocab_size 512`, `block_size 128`, `n_layer 4`, `n_head 4`, `n_embd 128`, `dropout 0.1`, `batch_size 32`, `max_steps 1500`, `learning_rate 3e-3` (warm-up 100 steps, then cosine decay), `weight_decay 0.1`, `grad_clip 1.0`, `temperature 0.8`, `top_k 40` |
| `step1_tokenizer.py` | Byte-level BPE: `train`, `encode`, `decode`, `save`, `load` | Text is split into words first, so merges never join two words |
| `step2_data.py` | Collects the notes, trains the tokenizer, encodes, `get_batch` | 10% of tokens held out for validation |
| `step3_attention_by_hand.py` | Q, K, V, scores, causal mask, softmax, output | 4 tokens, dimension 4 |
| `model.py` | `CausalSelfAttention` (written out, no built-in call), `MLP`, `Block`, `GPT`, `generate` | Pre-norm and residual connections; the output layer shares its weights with the input embedding (weight tying) |
| `step4_train.py` | AdamW training loop: forward → loss → backward → clip → step | Saves the best model by validation loss |
| `step5_generate.py` | Loads `out/model.pt`, samples text | `--prompt`, `--tokens`, `--temperature`, `--top-k`, `--show-probs` |
| `tests/test_llm.py` | Tokenizer round trip; attention never looks at the future; the model can memorise a sequence; shapes | 6 tests, run in a few seconds |
| `out/` | Created by the steps: `tokenizer.json`, `tokens.npy`, `model.pt`, `train_log.csv`, `loss_curve.png` | Not committed (`.gitignore`) |

## Your model next to real ones

| | This project | GPT-2 small (2019) |
|---|---|---|
| Parameters | 0.88 million | 124 million |
| Vocabulary | 512 | 50,257 |
| Context (tokens) | 128 | 1,024 |
| Layers × heads × width | 4 × 4 × 128 | 12 × 12 × 768 |
| Training text | 1.6 MB of your notes | about 40 GB of web text |

**The code is the same kind of code.** Change the numbers in `config.py`, add GPUs and data, and you have GPT-2. Modern LLMs add better position encodings, more data, instruction tuning and RLHF on top. Those are covered in [09 LLM Engineering Path](../09_LLM-Engineering-Path/README.md).

## Experiments

1. **Bigger brain:** set `n_layer 6` and `n_embd 192`. Does the validation loss drop below 2.8? How much longer does training take?
2. **Watch overfitting:** set `dropout 0.0` and `max_steps 3000`. The train loss keeps falling, but the validation loss stops improving and rises again.
3. **Tokenizer size:** try `vocab_size 1024`. You get fewer tokens per text, but each token is harder to predict. Compare the generated text.
4. **Temperature:** generate with `--temperature 0.3` (repetitive) and `1.3` (wild).
5. **Your own data:** point `collect_text` in `step2_data.py` at your PDFs' text, or at the CRA checklist.

**Security note:** a model only knows its training text. If you train on notes that contain secrets, the model can repeat them; this is called *training-data extraction*. Don't train on keys, passwords or NDA documents.

Next: [05 Build an agent from scratch](../05_Build-Agent-From-Scratch/README.md). An LLM on its own can only write text; an agent lets it act.

Or first **fine-tune this model** into a question-answering assistant: [16 Fine-tune an LLM](../16_Fine-Tune-LLM/README.md) (full fine-tuning, LoRA by hand, forgetting and replay).
