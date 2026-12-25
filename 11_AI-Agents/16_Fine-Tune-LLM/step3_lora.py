"""Step 3: LoRA fine-tuning: freeze the model, train two thin matrices next to each layer.

    python step3_lora.py                       # about 1 minute on 2 CPU cores
    python step3_lora.py --r 2                 # try a smaller rank

Writes out/lora_adapter.pt (only the A and B matrices).
"""
import argparse

import torch

import common as c
from lora import add_lora, lora_layers, merge, set_enabled


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=c.LORA["steps"])
    ap.add_argument("--lr", type=float, default=c.LORA["lr"])
    ap.add_argument("--r", type=int, default=c.LORA["r"], help="rank: width of the thin matrices")
    ap.add_argument("--alpha", type=float, default=None, help="scale numerator (default 2 * r)")
    args = ap.parse_args()
    alpha = args.alpha if args.alpha is not None else 2 * args.r

    tok = c.load_tokenizer()
    model, cfg = c.load_base()
    base = c.evaluate(model, cfg, tok)
    train = c.encode_all(tok, c.load_qa("train"), cfg.block_size)
    total = model.n_params()

    params = add_lora(model, args.r, alpha)                             # freeze everything, add A and B
    layer = lora_layers(model)[0]
    print(f"LoRA rank r={args.r}, alpha={alpha:g} (scale {alpha / args.r:g}) on "
          f"{len(lora_layers(model))} layers: attention qkv and proj, and both MLP layers, in 4 blocks")
    print(f"  example: qkv layer W is {tuple(layer.base.weight.shape)} = {layer.base.weight.numel():,} frozen numbers;"
          f" A is {tuple(layer.A.shape)}, B is {tuple(layer.B.shape)} = {layer.A.numel() + layer.B.numel():,} trainable")
    print(f"  trainable: {c.count(params):,} of {total:,} parameters ({c.count(params) / total:.1%})")
    print(f"  {args.steps} steps, learning rate {args.lr}")
    secs = c.finetune(model, cfg, train, params, args.steps, args.lr,
                      on_log=lambda s, l: print(f"  step {s:4d}  answer loss {l:.3f}"), log_every=100)
    size = c.save_adapter(model, c.OUT / "lora_adapter.pt", args.r, alpha)
    print(f"Done in {secs:.0f} s. Saved out/lora_adapter.pt ({size / 1e3:.0f} KB: only A and B; "
          f"the full model is {(c.OUT / 'full.pt').stat().st_size / 1e6:.1f} MB)\n" if (c.OUT / "full.pt").exists()
          else f"Done in {secs:.0f} s. Saved out/lora_adapter.pt ({size / 1e3:.0f} KB: only A and B)\n")

    print("RESULTS")
    r = c.evaluate(model, cfg, tok)
    c.print_report(r, base)
    print("\nSAMPLE ANSWERS")
    c.show_samples(model, tok)

    print("\nTHREE LoRA TRICKS")
    set_enabled(model, False)                                           # 1. switch the adapter off
    off = c.notes_loss(model, cfg)
    print(f"  1. Adapter OFF -> notes loss {off:.2f} = the base model exactly ({base['notes']:.2f}). "
          f"The base weights were never changed.")
    set_enabled(model, True)
    q = torch.tensor([tok.encode(c.prompt_text("What is SecOC?"))])
    model.eval()
    with torch.no_grad():
        before = model(q)[0]
    merge(model)                                                        # 2. fold B @ A into W
    with torch.no_grad():
        after = model(q)[0]
    print(f"  2. Merge W + scale * B @ A -> the merged model gives the same outputs "
          f"(largest difference {float((before - after).abs().max()):.1e}) and runs at full speed.")
    print("  3. One base model, many adapters: keep a small adapter file per task and load the one you need.")
    print("\nNext: python step4_replay.py")


if __name__ == "__main__":
    main()
