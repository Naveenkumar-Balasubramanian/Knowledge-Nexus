"""Step 5 - Generate text with your trained model.

    python step5_generate.py
    python step5_generate.py --prompt "Secure boot" --tokens 150 --temperature 0.7
    python step5_generate.py --show-probs "The boot ROM"      # look at the next-token probabilities
"""
import argparse

import torch

from config import OUT, Config
from model import GPT
from step1_tokenizer import BPETokenizer


def load():
    ckpt = torch.load(OUT / "model.pt", map_location="cpu")
    cfg = Config(**ckpt["config"])
    model = GPT(cfg)
    model.load_state_dict(ckpt["model"])
    model.eval()
    return model, BPETokenizer.load(OUT / "tokenizer.json"), cfg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", default="## Secure boot")
    ap.add_argument("--tokens", type=int, default=120)
    ap.add_argument("--temperature", type=float)
    ap.add_argument("--top-k", type=int)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--show-probs", metavar="TEXT", help="print the 10 most likely next tokens after TEXT")
    a = ap.parse_args()
    if not (OUT / "model.pt").exists():
        raise SystemExit("No model yet: run  python step4_train.py  first.")
    model, tok, cfg = load()
    torch.manual_seed(a.seed)

    if a.show_probs:
        ids = torch.tensor([tok.encode(a.show_probs)])
        probs = model(ids[:, -cfg.block_size:])[0][0, -1].softmax(-1)
        top = torch.topk(probs, 10)
        print(f"After {a.show_probs!r} the model expects:")
        for p, i in zip(top.values.tolist(), top.indices.tolist()):
            print(f"  {p:6.1%}  {tok.decode([i])!r}")
        return

    ids = torch.tensor([tok.encode(a.prompt)])
    out = model.generate(ids, a.tokens, a.temperature or cfg.temperature, a.top_k or cfg.top_k)
    print(tok.decode(out[0].tolist()))


if __name__ == "__main__":
    main()
