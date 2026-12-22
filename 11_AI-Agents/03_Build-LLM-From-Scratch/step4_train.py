"""Step 4 - Pre-train the GPT on your notes: learn to predict the next token.

    python step4_train.py                 # full run (config.max_steps, a few minutes on CPU)
    python step4_train.py --steps 200     # quick check

Writes out/model.pt (weights + config), out/train_log.csv and out/loss_curve.png.
"""
import argparse
import csv
import math
import time
from dataclasses import replace

import torch

from config import OUT, Config, as_dict
from model import GPT
from step1_tokenizer import BPETokenizer
from step2_data import get_batch, load_tokens


def lr_at(step: int, cfg: Config) -> float:
    """Linear warm-up, then cosine decay down to 10 % of the peak."""
    if step < cfg.warmup_steps:
        return cfg.learning_rate * (step + 1) / cfg.warmup_steps
    p = (step - cfg.warmup_steps) / max(1, cfg.max_steps - cfg.warmup_steps)
    return cfg.learning_rate * (0.1 + 0.45 * (1 + math.cos(math.pi * min(p, 1.0))))


@torch.no_grad()
def estimate_loss(model, train, val, cfg, gen):
    model.eval()
    out = {}
    for name, data in (("train", train), ("val", val)):
        losses = [model(*get_batch(data, cfg.batch_size, cfg.block_size, gen))[1].item()
                  for _ in range(cfg.eval_batches)]
        out[name] = sum(losses) / len(losses)
    model.train()
    return out


def train(cfg: Config) -> dict:
    torch.manual_seed(cfg.seed)
    torch.set_num_threads(max(1, torch.get_num_threads()))
    train_data, val_data = load_tokens(cfg)
    tok = BPETokenizer.load(OUT / "tokenizer.json")
    cfg = replace(cfg, vocab_size=tok.size)

    model = GPT(cfg)
    print(f"Model: {model.n_params():,} parameters | {len(train_data):,} training tokens | "
          f"{cfg.max_steps} steps of {cfg.batch_size}x{cfg.block_size} tokens")
    print(f"A model that knows nothing has loss ln({cfg.vocab_size}) = {math.log(cfg.vocab_size):.2f}")

    decay = [p for p in model.parameters() if p.dim() >= 2]       # weight matrices
    no_decay = [p for p in model.parameters() if p.dim() < 2]     # biases, LayerNorm
    opt = torch.optim.AdamW([{"params": decay, "weight_decay": cfg.weight_decay},
                             {"params": no_decay, "weight_decay": 0.0}], lr=cfg.learning_rate, betas=(0.9, 0.95))
    gen = torch.Generator().manual_seed(cfg.seed)
    log, best, t0 = [], float("inf"), time.time()

    for step in range(cfg.max_steps + 1):
        if step % cfg.eval_every == 0 or step == cfg.max_steps:
            losses = estimate_loss(model, train_data, val_data, cfg, gen)
            log.append({"step": step, **losses, "lr": lr_at(step, cfg), "seconds": round(time.time() - t0, 1)})
            flag = ""
            if losses["val"] < best:                                     # keep the best model only
                best = losses["val"]
                torch.save({"model": model.state_dict(), "config": as_dict(cfg)}, OUT / "model.pt")
                flag = "  saved"
            print(f"step {step:5d} | train {losses['train']:.3f} | val {losses['val']:.3f} | "
                  f"{time.time() - t0:6.1f} s{flag}")
        if step == cfg.max_steps:
            break
        for g in opt.param_groups:
            g["lr"] = lr_at(step, cfg)
        x, y = get_batch(train_data, cfg.batch_size, cfg.block_size, gen)
        _, loss = model(x, y)                       # 1. forward: how wrong are the predictions?
        opt.zero_grad(set_to_none=True)
        loss.backward()                             # 2. backward: gradient of the loss for every weight
        torch.nn.utils.clip_grad_norm_(model.parameters(), cfg.grad_clip)
        opt.step()                                  # 3. update: move every weight a little downhill

    with open(OUT / "train_log.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(log[0]))
        w.writeheader()
        w.writerows(log)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.figure(figsize=(6, 3.5))
        plt.plot([r["step"] for r in log], [r["train"] for r in log], label="train")
        plt.plot([r["step"] for r in log], [r["val"] for r in log], label="validation")
        plt.xlabel("step"), plt.ylabel("loss (lower = better)"), plt.legend(), plt.title("Pre-training loss")
        plt.tight_layout()
        plt.savefig(OUT / "loss_curve.png", dpi=120)
    except ImportError:
        pass
    print(f"Best validation loss {best:.3f} (perplexity {math.exp(best):.1f}: the model is about as unsure as "
          f"picking from {math.exp(best):.0f} tokens). Saved out/model.pt")
    return {"best_val": best, "log": log}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, help="override config.max_steps")
    a = ap.parse_args()
    c = Config()
    train(replace(c, max_steps=a.steps) if a.steps else c)
