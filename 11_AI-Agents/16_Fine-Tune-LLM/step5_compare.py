"""Step 5: compare every model side by side: base, full, LoRA, and both with replay.

    python step5_compare.py                    # about 1 minute; needs steps 2, 3 and 4 first

Writes out/compare.md (the same table, ready to paste into EXPERIMENTS.md).
"""
import common as c


def main():
    tok = c.load_tokenizer()
    base, cfg = c.load_base()
    total = base.n_params()
    lora_trainable = None
    rows = [("Base model (04, no fine-tuning)", base, 0, 0)]
    for label, path, step in (("Full fine-tuning", c.OUT / "full.pt", "step2_full_finetune.py"),
                              ("LoRA r=8", c.OUT / "lora_adapter.pt", "step3_lora.py"),
                              ("Full fine-tuning + replay", c.OUT / "full_replay.pt", "step4_replay.py"),
                              ("LoRA r=8 + replay", c.OUT / "lora_replay_adapter.pt", "step4_replay.py")):
        c.need(path, step)
        if "LoRA" in label:
            model = c.load_lora(path)
            lora_trainable = lora_trainable or sum(v.numel() for k, v in model.state_dict().items()
                                                   if k.endswith((".A", ".B")))
            rows.append((label, model, lora_trainable, path.stat().st_size))
        else:
            rows.append((label, c.load_full(path), total, path.stat().st_size))

    head = ("| Model | Trainable params | Saved file | Keywords: train | reworded | unseen | Notes loss |\n"
            "|---|---|---|---|---|---|---|")
    lines = [head]
    samples = []
    for label, model, trainable, size in rows:
        r = c.evaluate(model, cfg, tok)
        file = "–" if not size else (f"{size / 1e6:.1f} MB" if size > 1e6 else f"{size / 1e3:.0f} KB")
        share = "0" if not trainable else f"{trainable:,} ({trainable / total:.1%})"
        lines.append(f"| {label} | {share} | {file} | {r['kw_train']:.0%} | {r['kw_reworded']:.0%} | "
                     f"{r['kw_unseen']:.0%} | {r['notes']:.2f} |")
        samples.append((label, [c.answer(model, tok, q) for _, q in c.SAMPLES]))
    table = "\n".join(lines)
    print(table)
    print("\nSAMPLE ANSWERS")
    for (_, q), i in zip(c.SAMPLES, range(len(c.SAMPLES))):
        print(f"\n  Q: {q}")
        for label, answers in samples:
            print(f"    {label:<32} {answers[i] or '(nothing)'}")
    c.OUT.mkdir(exist_ok=True)
    (c.OUT / "compare.md").write_text(table + "\n", encoding="utf-8")
    print("\nSaved out/compare.md")


if __name__ == "__main__":
    main()
