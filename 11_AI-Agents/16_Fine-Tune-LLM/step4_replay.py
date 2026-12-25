"""Step 4: catastrophic forgetting, and the simple fix: replay some of the old data while fine-tuning.

    python step4_replay.py                     # about 2.5 minutes on 2 CPU cores
    python step4_replay.py --replay 0.3        # weaker replay

Every training step now has TWO losses:
    loss = answer loss on Q&A examples  +  replay * next-token loss on random snippets of your notes
Writes out/full_replay.pt and out/lora_replay_adapter.pt.
"""
import argparse

import common as c
from lora import add_lora


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--replay", type=float, default=c.REPLAY, help="weight of the notes loss (0 = no replay)")
    args = ap.parse_args()

    tok = c.load_tokenizer()
    base_model, cfg = c.load_base()
    base = c.evaluate(base_model, cfg, tok)
    train = c.encode_all(tok, c.load_qa("train"), cfg.block_size)
    log = lambda s, l: print(f"  step {s:4d}  answer loss {l:.3f}")   # noqa: E731

    print(f"A. FULL fine-tuning + replay (weight {args.replay})")
    model, _ = c.load_base()
    secs = c.finetune(model, cfg, train, list(model.parameters()), c.FULL["steps"], c.FULL["lr"],
                      replay=args.replay, on_log=log, log_every=100)
    c.save_full(model, cfg, c.OUT / "full_replay.pt")
    print(f"  done in {secs:.0f} s")
    c.print_report(c.evaluate(model, cfg, tok), base)

    print(f"\nB. LoRA + replay (weight {args.replay})")
    model, _ = c.load_base()
    params = add_lora(model, c.LORA["r"], c.LORA["alpha"])
    secs = c.finetune(model, cfg, train, params, c.LORA["steps"], c.LORA["lr"],
                      replay=args.replay, on_log=log, log_every=200)
    c.save_adapter(model, c.OUT / "lora_replay_adapter.pt", c.LORA["r"], c.LORA["alpha"])
    print(f"  done in {secs:.0f} s")
    c.print_report(c.evaluate(model, cfg, tok), base)

    print("\nWhat to notice: the notes loss stays close to the base model's, while the training answers are\n"
          "still learned. Replay costs extra compute per step and needs some of the ORIGINAL data.\n"
          "Real projects do the same: they mix general data into the fine-tuning set.\n"
          "Next: python step5_compare.py")


if __name__ == "__main__":
    main()
