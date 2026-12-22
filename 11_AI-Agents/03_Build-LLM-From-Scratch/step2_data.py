"""Step 2 - Data: turn your own notes into training tokens.

Pre-training data for big LLMs is "the internet". Ours is every Markdown file of this repository.
This step:
  1. collects the text (no download needed),
  2. trains the BPE tokenizer from step 1 on it,
  3. encodes all text to token ids and saves them,
  4. shows how a training batch looks: input x and target y = x shifted by one token.

    python step2_data.py
"""
import subprocess
import time

import numpy as np
import torch

from config import OUT, REPO, Config
from step1_tokenizer import BPETokenizer


def collect_text(max_chars: int) -> str:
    """All tracked .md files of the repo, in a fixed order, joined with blank lines."""
    try:
        files = subprocess.run(["git", "-C", str(REPO), "ls-files", "*.md"], capture_output=True,
                               text=True, check=True).stdout.split()
        paths = [REPO / f for f in sorted(files)]
    except (OSError, subprocess.CalledProcessError):          # not a git checkout: just walk the folders
        paths = sorted(p for p in REPO.rglob("*.md") if ".git" not in p.parts and "site" not in p.parts)
    parts, total = [], 0
    for p in paths:
        if not p.is_file():
            continue
        t = p.read_text(encoding="utf-8", errors="ignore")
        parts.append(t)
        total += len(t)
        if total >= max_chars:
            break
    return "\n\n".join(parts)[:max_chars]


def prepare(cfg: Config) -> None:
    OUT.mkdir(exist_ok=True)
    text = collect_text(cfg.max_chars)
    print(f"1. Training text: {len(text):,} characters from your notes")

    t0 = time.time()
    tok = BPETokenizer()
    tok.train(text, cfg.vocab_size)
    tok.save(OUT / "tokenizer.json")
    print(f"2. Tokenizer: {tok.size} tokens learned in {time.time() - t0:.1f} s; longest tokens: "
          + ", ".join(repr(tok.vocab[i].decode('utf-8', 'replace')) for i in
                      sorted(range(256, tok.size), key=lambda i: -len(tok.vocab[i]))[:6]))

    t0 = time.time()
    ids = np.array(tok.encode(text), dtype=np.uint16)
    np.save(OUT / "tokens.npy", ids)
    print(f"3. Encoded to {len(ids):,} tokens in {time.time() - t0:.1f} s "
          f"({len(text) / len(ids):.2f} characters per token)")

    data = torch.from_numpy(ids.astype(np.int64))
    x, y = get_batch(data, batch_size=1, block_size=12, generator=torch.Generator().manual_seed(0))
    print("4. One training example (the model must predict y from x, one position at a time):")
    print("   x:", [tok.decode([i]) for i in x[0].tolist()])
    print("   y:", [tok.decode([i]) for i in y[0].tolist()])


def load_tokens(cfg: Config):
    """Return (train, val) token tensors. Runs prepare() first if needed."""
    if not (OUT / "tokens.npy").exists():
        prepare(cfg)
    data = torch.from_numpy(np.load(OUT / "tokens.npy").astype(np.int64))
    n = int(len(data) * (1 - cfg.val_fraction))
    return data[:n], data[n:]


def get_batch(data: torch.Tensor, batch_size: int, block_size: int, generator=None):
    """Pick random windows. y is x shifted left by one: at every position, 'the next token'."""
    starts = torch.randint(len(data) - block_size - 1, (batch_size,), generator=generator)
    x = torch.stack([data[s:s + block_size] for s in starts])
    y = torch.stack([data[s + 1:s + block_size + 1] for s in starts])
    return x, y


if __name__ == "__main__":
    prepare(Config())
