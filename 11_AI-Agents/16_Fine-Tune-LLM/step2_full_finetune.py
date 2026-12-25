"""Step 2: FULL fine-tuning: every one of the 875,264 weights is allowed to change.

    python step2_full_finetune.py              # about 30 s on 2 CPU cores
    python step2_full_finetune.py --steps 600 --lr 1e-3

Writes out/full.pt (the whole model).
"""
import argparse

import common as c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=c.FULL["steps"])
    ap.add_argument("--lr", type=float, default=c.FULL["lr"])
    args = ap.parse_args()

    tok = c.load_tokenizer()
    model, cfg = c.load_base()
    base = c.evaluate(model, cfg, tok)
    train = c.encode_all(tok, c.load_qa("train"), cfg.block_size)

    params = list(model.parameters())                                   # ALL weights train
    print(f"Full fine-tuning: {c.count(params):,} trainable parameters (100 % of the model), "
          f"{args.steps} steps, learning rate {args.lr}")
    secs = c.finetune(model, cfg, train, params, args.steps, args.lr,
                      on_log=lambda s, l: print(f"  step {s:4d}  answer loss {l:.3f}"))
    size = c.save_full(model, cfg, c.OUT / "full.pt")
    print(f"Done in {secs:.0f} s. Saved out/full.pt ({size / 1e6:.1f} MB: a complete copy of the model)\n")

    print("RESULTS")
    c.print_report(c.evaluate(model, cfg, tok), base)
    print("\nSAMPLE ANSWERS")
    c.show_samples(model, tok)
    print("\nWhat to notice:\n"
          "  * train: it learned the answers almost word for word.\n"
          "  * reworded: much weaker. The model learned 'this question -> this answer', not the facts.\n"
          "  * unseen: it still answers confidently, with a memorised answer to a DIFFERENT question.\n"
          "    That is a hallucination: fine-tuning teaches format and style, not new knowledge.\n"
          "  * notes loss went UP: the model forgot part of its old skill (catastrophic forgetting).\n"
          "Next: python step3_lora.py")


if __name__ == "__main__":
    main()
