"""Every setting of the LLM in one place. Change a value here, then re-run the steps.

Sizes are chosen so that training finishes in a few minutes on a laptop CPU (no GPU).
"""
from dataclasses import dataclass, asdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]                      # the Knowledge-Nexus folder: its notes are our training text
OUT = HERE / "out"                          # everything this project creates goes here (git-ignored)


@dataclass
class Config:
    # ---- data / tokenizer (step 1 and 2)
    max_chars: int = 2_000_000              # cap on training text (the repo has about 1.6 M characters of notes)
    vocab_size: int = 512                   # 256 raw bytes + 256 learned BPE merges
    val_fraction: float = 0.1               # last 10 % of the tokens are kept for validation

    # ---- model (model.py)
    block_size: int = 128                   # context length: how many tokens the model can look back
    n_layer: int = 4                        # transformer blocks stacked on top of each other
    n_head: int = 4                         # attention heads per block (n_embd must divide by n_head)
    n_embd: int = 128                       # width of every token vector
    dropout: float = 0.1                    # randomly zero 10 % of activations while training (less overfitting)

    # ---- training (step 4)
    batch_size: int = 32                    # sequences per step
    max_steps: int = 1500                   # optimizer steps (about 9 min on 2 CPU cores, less with more cores)
    learning_rate: float = 3e-3             # peak learning rate (warm-up, then cosine decay to 10 %)
    warmup_steps: int = 100
    weight_decay: float = 0.1               # AdamW weight decay on the big weight matrices only
    grad_clip: float = 1.0                  # cap the gradient norm: stops rare huge updates
    eval_every: int = 100                   # measure train/val loss every N steps
    eval_batches: int = 20                  # batches averaged per measurement
    seed: int = 1337

    # ---- generation (step 5)
    temperature: float = 0.8                # < 1 = safer, > 1 = more creative
    top_k: int = 40                         # sample only from the 40 most likely next tokens


def as_dict(cfg: Config) -> dict:
    return asdict(cfg)
