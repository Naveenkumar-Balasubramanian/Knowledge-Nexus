"""Shared code for the fine-tuning steps: load the 04 model, build Q&A batches, measure the results.

The base model is the small GPT you trained in project 04 (04_Build-LLM-From-Scratch): it writes
text that looks like your notes. Fine-tuning turns it into a model that ANSWERS QUESTIONS.
"""
import json
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
LLM04 = HERE.parent / "04_Build-LLM-From-Scratch"        # we reuse its model, tokenizer and trained weights
sys.path.insert(0, str(LLM04))
from config import Config                                 # noqa: E402  (04's settings class)
from model import GPT                                     # noqa: E402  (04's transformer)
from step1_tokenizer import BPETokenizer                  # noqa: E402  (04's BPE tokenizer)

BASE_CKPT = LLM04 / "out" / "model.pt"                    # written by 04's step4_train.py
TOKENIZER = LLM04 / "out" / "tokenizer.json"              # written by 04's step1/step2
NOTES = LLM04 / "out" / "tokens.npy"                      # your notes as tokens (to measure forgetting)
DATA = HERE / "data"
OUT = HERE / "out"                                        # everything this project creates (git-ignored)
IGNORE = -100                                             # targets with this value add nothing to the loss
SEED = 1337


# ----------------------------------------------------------------------------- loading
def need_04() -> None:
    """Stop with a clear message if project 04 has not been trained yet."""
    missing = [p for p in (BASE_CKPT, TOKENIZER, NOTES) if not p.exists()]
    if missing:
        sys.exit("Train the base model in project 04 first:\n"
                 "  cd ../04_Build-LLM-From-Scratch\n"
                 "  python step1_tokenizer.py && python step2_data.py && python step4_train.py\n"
                 f"(missing: {', '.join(p.name for p in missing)})")


def load_base() -> tuple[GPT, Config]:
    """The pretrained model from project 04: our starting point."""
    need_04()
    ckpt = torch.load(BASE_CKPT, map_location="cpu")
    cfg = Config(**ckpt["config"])
    model = GPT(cfg)
    model.load_state_dict(ckpt["model"])
    return model, cfg


def load_tokenizer() -> BPETokenizer:
    need_04()
    return BPETokenizer.load(TOKENIZER)


def load_qa(name: str) -> list[dict]:
    """name = 'train', 'reworded' or 'unseen'."""
    with open(DATA / f"qa_{name}.jsonl", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


# ----------------------------------------------------------------------------- the prompt format
def prompt_text(question: str) -> str:
    """The template the model learns. Generation later stops at the newline after the answer."""
    return f"Q: {question}\nA:"


def encode_example(tok: BPETokenizer, question: str, answer: str) -> tuple[list[int], list[int]]:
    """Token ids of 'Q: ...\\nA: answer\\n' and the targets, with the question part masked out.

    The model predicts token i+1 from tokens 0..i, so targets are the ids shifted by one.
    Targets inside the prompt get IGNORE: we only teach the model to write ANSWERS,
    not to predict our questions.
    """
    p = tok.encode(prompt_text(question))
    a = tok.encode(" " + answer + "\n")
    ids = p + a
    x = ids[:-1]
    y = ids[1:]
    y = [IGNORE] * (len(p) - 1) + y[len(p) - 1:]          # first answer token is predicted from the last prompt token
    return x, y


def make_batch(examples: list[tuple[list[int], list[int]]]) -> tuple[torch.Tensor, torch.Tensor]:
    """Pad a list of (x, y) to the same length: pad input with 0, pad targets with IGNORE."""
    T = max(len(x) for x, _ in examples)
    X = torch.zeros(len(examples), T, dtype=torch.long)
    Y = torch.full((len(examples), T), IGNORE, dtype=torch.long)
    for i, (x, y) in enumerate(examples):
        X[i, :len(x)] = torch.tensor(x)
        Y[i, :len(y)] = torch.tensor(y)
    return X, Y


def encode_all(tok, items: list[dict], block_size: int) -> list[tuple[list[int], list[int]]]:
    out = [encode_example(tok, it["question"], it["answer"]) for it in items]
    too_long = [it["question"] for (x, _), it in zip(out, items) if len(x) > block_size]
    assert not too_long, f"examples longer than block_size {block_size}: {too_long}"
    return out


# ----------------------------------------------------------------------------- measuring
@torch.no_grad()
def answer_loss(model: GPT, encoded) -> float:
    """Average loss on the ANSWER tokens only (lower = the model expects the right answer)."""
    model.eval()
    X, Y = make_batch(encoded)
    _, loss = model(X, Y)
    return loss.item()


@torch.no_grad()
def notes_loss(model: GPT, cfg: Config, batches: int = 20) -> float:
    """Loss on your notes (04's validation text). If it goes UP after fine-tuning, the model forgot."""
    model.eval()
    data = torch.from_numpy(np.load(NOTES).astype(np.int64))
    val = data[int(len(data) * (1 - cfg.val_fraction)):]
    g = torch.Generator().manual_seed(SEED)                # the same text every time, so results compare
    losses = []
    for _ in range(batches):
        ix = torch.randint(len(val) - cfg.block_size - 1, (16,), generator=g)
        x = torch.stack([val[i:i + cfg.block_size] for i in ix])
        y = torch.stack([val[i + 1:i + cfg.block_size + 1] for i in ix])
        losses.append(model(x, y)[1].item())
    return sum(losses) / len(losses)


@torch.no_grad()
def answer(model: GPT, tok: BPETokenizer, question: str, max_new: int = 60) -> str:
    """Greedy generation (always the most likely token) until the model writes a newline."""
    model.eval()
    ids = tok.encode(prompt_text(question))
    start = len(ids)
    for _ in range(max_new):
        logits, _ = model(torch.tensor([ids[-model.cfg.block_size:]]))
        ids.append(int(logits[0, -1].argmax()))
        text = tok.decode(ids[start:])
        if "\n" in text:
            return text.split("\n")[0].strip()
    return tok.decode(ids[start:]).strip()


def keyword_score(model: GPT, tok: BPETokenizer, items: list[dict]) -> float:
    """Share of expected keywords that appear in the model's answers (0 = none, 1 = all)."""
    hit = total = 0
    for it in items:
        text = answer(model, tok, it["question"]).lower()
        hit += sum(k.lower() in text for k in it["keywords"])
        total += len(it["keywords"])
    return hit / total


# ----------------------------------------------------------------------------- settings
# Chosen by trying a few values on a 2-core CPU (see README "How the settings were chosen").
FULL = dict(steps=300, lr=5e-4)                 # full fine-tuning: every weight changes, so a small learning rate
LORA = dict(steps=600, lr=3e-3, r=8, alpha=16)  # LoRA: few weights, so a larger learning rate and more steps
REPLAY = 1.0                                    # weight of the "remember your notes" loss in step 4
BATCH = 16                                      # Q&A examples per step
REPLAY_BATCH = 8                                # note snippets per step when replaying


# ----------------------------------------------------------------------------- training loop
def notes_train_tokens(cfg: Config) -> torch.Tensor:
    data = torch.from_numpy(np.load(NOTES).astype(np.int64))
    return data[:int(len(data) * (1 - cfg.val_fraction))]          # 04's TRAINING part of the notes


def finetune(model: GPT, cfg: Config, encoded_train, params, steps: int, lr: float, replay: float = 0.0,
             log_every: int = 50, on_log=None) -> float:
    """Fine-tuning loop: random mini-batches of Q&A examples, AdamW, constant learning rate.

    replay > 0 adds a second loss on random snippets of your notes (the base model's original job),
    so the model keeps that skill while it learns the new one.
    """
    torch.manual_seed(SEED)
    opt = torch.optim.AdamW(params, lr=lr, weight_decay=0.0)
    g = torch.Generator().manual_seed(SEED)
    notes = notes_train_tokens(cfg) if replay else None
    t0 = time.time()
    for step in range(1, steps + 1):
        model.train()
        pick = torch.randint(len(encoded_train), (BATCH,), generator=g).tolist()
        X, Y = make_batch([encoded_train[i] for i in pick])
        _, loss = model(X, Y)                                         # learn to answer
        qa = loss.item()
        if replay:
            ix = torch.randint(len(notes) - cfg.block_size - 1, (REPLAY_BATCH,), generator=g)
            x = torch.stack([notes[i:i + cfg.block_size] for i in ix])
            y = torch.stack([notes[i + 1:i + cfg.block_size + 1] for i in ix])
            loss = loss + replay * model(x, y)[1]                     # ... and keep writing like the notes
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        opt.step()
        if on_log and (step == 1 or step % log_every == 0):
            on_log(step, qa)
    return time.time() - t0


def count(params) -> int:
    return sum(p.numel() for p in params)


# ----------------------------------------------------------------------------- one standard report
SETS = ("train", "reworded", "unseen")
SAMPLES = (("train", "What is the root of trust in secure boot?"),
           ("reworded", "Where does trust start in secure boot?"),
           ("unseen", "What is a nonce?"))


def evaluate(model: GPT, cfg: Config, tok: BPETokenizer) -> dict:
    """Keyword score and answer loss on the three question sets, plus the notes loss (forgetting)."""
    r = {}
    for name in SETS:
        items = load_qa(name)
        r[f"kw_{name}"] = keyword_score(model, tok, items)
        r[f"loss_{name}"] = answer_loss(model, encode_all(tok, items, cfg.block_size))
    r["notes"] = notes_loss(model, cfg)
    return r


def print_report(r: dict, base: dict | None = None) -> None:
    print(f"  {'question set':<34}{'keywords found':>16}{'answer loss':>14}")
    labels = {"train": "train (questions it learned)", "reworded": "reworded (same facts, new words)",
              "unseen": "unseen (facts it never saw)"}
    for name in SETS:
        print(f"  {labels[name]:<34}{r[f'kw_{name}']:>15.0%}{r[f'loss_{name}']:>14.2f}")
    extra = f"   (base model: {base['notes']:.2f})" if base else ""
    print(f"  {'notes loss (forgetting check)':<34}{'':>16}{r['notes']:>14.2f}{extra}")


def show_samples(model: GPT, tok: BPETokenizer) -> None:
    for name, q in SAMPLES:
        print(f"  [{name}] Q: {q}\n           A: {answer(model, tok, q) or '(nothing: it wrote a newline straight away)'}")


# ----------------------------------------------------------------------------- saving and loading
def save_full(model: GPT, cfg: Config, path: Path) -> int:
    OUT.mkdir(exist_ok=True)
    torch.save({"model": model.state_dict(), "config": cfg.__dict__}, path)
    return path.stat().st_size


def load_full(path: Path) -> GPT:
    ckpt = torch.load(path, map_location="cpu")
    model = GPT(Config(**ckpt["config"]))
    model.load_state_dict(ckpt["model"])
    return model


def save_adapter(model: GPT, path: Path, r: int, alpha: float) -> int:
    from lora import adapter_state
    OUT.mkdir(exist_ok=True)
    torch.save({"r": r, "alpha": alpha, "state": adapter_state(model)}, path)
    return path.stat().st_size


def load_lora(path: Path) -> GPT:
    """The base model from 04 + a LoRA adapter file = the fine-tuned model."""
    from lora import add_lora
    saved = torch.load(path, map_location="cpu")
    model, _ = load_base()
    add_lora(model, saved["r"], saved["alpha"])
    model.load_state_dict(saved["state"], strict=False)               # only A and B are in the file
    return model


def need(path: Path, step: str) -> None:
    if not path.exists():
        sys.exit(f"{path.name} not found: run {step} first.")
