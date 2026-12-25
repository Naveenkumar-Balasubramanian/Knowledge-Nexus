"""Step 6 (optional): the same LoRA fine-tuning on a REAL pretrained model, with Hugging Face PEFT.

    pip install -r requirements-real.txt
    python step6_real_model_lora.py                  # first run downloads SmolLM2-135M-Instruct (about 270 MB)
    python step6_real_model_lora.py --steps 120      # train longer

Steps 1-5 built LoRA by hand on a 0.9 M-parameter model. Here the same idea runs on a 135 M-parameter
instruction model (SmolLM2-135M-Instruct, Apache 2.0) with the PEFT library, the way real projects do it.
It runs on a CPU: roughly 1-3 s per step on a laptop. No GPU needed.

Writes out/smollm2-lora/ (the adapter only: a few MB, not the 270 MB model).
"""
import argparse
import time

import torch

import common as c

DEFAULT_MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"


def build_examples(tok, items, max_len=160):
    """Chat-format each Q&A pair and mask the prompt, exactly as in step 1 but with the model's own template."""
    out = []
    for it in items:
        user = [{"role": "user", "content": it["question"]}]
        prompt = tok.apply_chat_template(user, add_generation_prompt=True, tokenize=False)
        full = tok.apply_chat_template(user + [{"role": "assistant", "content": it["answer"]}], tokenize=False)
        p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
        ids = tok(full, add_special_tokens=False)["input_ids"][:max_len]
        labels = [c.IGNORE] * len(p_ids) + ids[len(p_ids):]           # learn only the assistant's answer
        out.append((ids, labels[:len(ids)]))
    return out


def batch(examples, pad_id):
    T = max(len(i) for i, _ in examples)
    ids = torch.full((len(examples), T), pad_id, dtype=torch.long)
    lab = torch.full((len(examples), T), c.IGNORE, dtype=torch.long)
    att = torch.zeros((len(examples), T), dtype=torch.long)
    for k, (i, l) in enumerate(examples):
        ids[k, :len(i)], lab[k, :len(l)], att[k, :len(i)] = torch.tensor(i), torch.tensor(l), 1
    return ids, lab, att


@torch.no_grad()
def ask(model, tok, question, max_new=40):
    model.eval()
    prompt = tok.apply_chat_template([{"role": "user", "content": question}], add_generation_prompt=True,
                                     tokenize=False)
    enc = tok(prompt, return_tensors="pt", add_special_tokens=False)
    out = model.generate(**enc, max_new_tokens=max_new, do_sample=False, pad_token_id=tok.pad_token_id)
    return tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True).strip().split("\n")[0]


def score(model, tok, items):
    hit = total = 0
    for it in items:
        a = ask(model, tok, it["question"]).lower()
        hit += sum(k.lower() in a for k in it["keywords"])
        total += len(it["keywords"])
    return hit / total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=DEFAULT_MODEL, help="Hugging Face model id or a local folder")
    ap.add_argument("--steps", type=int, default=60)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--r", type=int, default=8)
    ap.add_argument("--batch", type=int, default=4)
    ap.add_argument("--out", default=str(c.OUT / "smollm2-lora"))
    args = ap.parse_args()

    from peft import LoraConfig, get_peft_model                       # pip install -r requirements-real.txt
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.manual_seed(c.SEED)
    tok = AutoTokenizer.from_pretrained(args.model)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.float32)
    sets = {n: c.load_qa(n) for n in c.SETS}

    print(f"Model: {args.model}  ({sum(p.numel() for p in model.parameters()) / 1e6:.1f} M parameters)")
    print("\nBEFORE fine-tuning:")
    for name, q in c.SAMPLES:
        print(f"  [{name}] {q}\n      -> {ask(model, tok, q)}")
    before = {n: score(model, tok, sets[n]) for n in ("reworded", "unseen")}

    cfg = LoraConfig(r=args.r, lora_alpha=2 * args.r, lora_dropout=0.05, target_modules="all-linear",
                     task_type="CAUSAL_LM")
    model = get_peft_model(model, cfg)                                  # freeze the model, add LoRA A and B
    model.print_trainable_parameters()

    train = build_examples(tok, sets["train"])
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=args.lr)
    g = torch.Generator().manual_seed(c.SEED)
    t0 = time.time()
    for step in range(1, args.steps + 1):
        model.train()
        pick = torch.randint(len(train), (args.batch,), generator=g).tolist()
        ids, lab, att = batch([train[i] for i in pick], tok.pad_token_id)
        loss = model(input_ids=ids, attention_mask=att, labels=lab).loss  # Hugging Face shifts labels for us
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        opt.step()
        if step == 1 or step % 10 == 0:
            print(f"  step {step:4d}  loss {loss.item():.3f}  ({time.time() - t0:.0f} s)")

    print("\nAFTER fine-tuning:")
    for name, q in c.SAMPLES:
        print(f"  [{name}] {q}\n      -> {ask(model, tok, q)}")
    after = {n: score(model, tok, sets[n]) for n in ("reworded", "unseen")}
    print(f"\n  keywords found   reworded: {before['reworded']:.0%} -> {after['reworded']:.0%}"
          f"   unseen: {before['unseen']:.0%} -> {after['unseen']:.0%}")
    model.save_pretrained(args.out)                                     # saves ONLY the adapter
    print(f"  adapter saved to {args.out}")
    print("\nWhat to look for: a real pretrained model can already answer many of these questions before\n"
          "fine-tuning, because it learned them in pre-training. Fine-tuning mostly changes the STYLE\n"
          "(short, one-sentence answers like the training data). Compare the 'unseen' score with the tiny\n"
          "model's in step 5: knowledge comes from pre-training, not from a 60-example fine-tune.")


if __name__ == "__main__":
    main()
