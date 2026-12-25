"""Ask any of the models your own question.

    python ask.py "What is SecOC?"                       # asks every model that exists in out/
    python ask.py --model lora "What does an HSM do?"    # base | full | lora | full_replay | lora_replay
"""
import argparse

import common as c

MODELS = {"base": None, "full": "full.pt", "lora": "lora_adapter.pt",
          "full_replay": "full_replay.pt", "lora_replay": "lora_replay_adapter.pt"}


def load(name: str):
    if name == "base":
        return c.load_base()[0]
    path = c.OUT / MODELS[name]
    return c.load_lora(path) if "lora" in name else c.load_full(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--model", choices=list(MODELS), help="one model (default: every model that exists)")
    args = ap.parse_args()
    tok = c.load_tokenizer()
    names = [args.model] if args.model else [n for n, f in MODELS.items() if f is None or (c.OUT / f).exists()]
    print(f"Q: {args.question}")
    for name in names:
        if MODELS[name] and not (c.OUT / MODELS[name]).exists():
            print(f"  {name:<12} (not trained yet)")
            continue
        print(f"  {name:<12} {c.answer(load(name), tok, args.question) or '(nothing)'}")


if __name__ == "__main__":
    main()
