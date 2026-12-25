"""Step 1: the fine-tuning data, the prompt format, the loss mask, and the base model's starting point.

    python step1_dataset.py
"""
import torch

import common as c


def main():
    tok = c.load_tokenizer()
    model, cfg = c.load_base()
    train = c.load_qa("train")

    print("1. THE DATA: question and answer pairs (data/*.jsonl)")
    print(f"   train    : {len(train)} pairs the model learns from")
    print(f"   reworded : {len(c.load_qa('reworded'))} pairs: the SAME facts, asked in other words (tests understanding)")
    print(f"   unseen   : {len(c.load_qa('unseen'))} pairs: facts that are NOT in the training data (tests knowledge)")
    ex = train[0]
    print(f"   example  : {ex}\n")

    print("2. THE PROMPT FORMAT: every example becomes one short text")
    text = c.prompt_text(ex["question"]) + " " + ex["answer"] + "\n"
    print("   " + repr(text) + "\n")

    print("3. THE LOSS MASK: the model only learns to predict ANSWER tokens")
    x, y = c.encode_example(tok, ex["question"], ex["answer"])
    learned = [t for t in y if t != c.IGNORE]                         # the target tokens that count
    ignored = len(y) - len(learned)
    print(f"   {len(x) + 1} tokens. The model predicts each token from the ones before it.")
    print(f"   ignored ({ignored:2d} targets): {c.prompt_text(ex['question'])!r}   (the very first token is never a target)")
    print(f"   learned ({len(learned):2d} targets): {tok.decode(learned)!r}")
    print("   In the code the ignored targets are set to -100, which PyTorch's cross-entropy skips.")
    print("   Why mask the question? We want an answering model, not one that learns to invent questions.\n")

    print("4. THE BASE MODEL (project 04) has never seen this format")
    torch.manual_seed(c.SEED)
    ids = torch.tensor([tok.encode(c.prompt_text("What does secure boot check?"))])
    out = model.eval().generate(ids, 40, temperature=cfg.temperature, top_k=cfg.top_k)
    print("   prompt + 40 sampled tokens: " + repr(tok.decode(out[0].tolist())))
    print("   It just continues with note-like text: it does not know that 'A:' means 'answer now'.\n")

    print("5. BASELINE SCORES (before fine-tuning)")
    base = c.evaluate(model, cfg, tok)
    c.print_report(base)
    print("\nNext: python step2_full_finetune.py")


if __name__ == "__main__":
    main()
