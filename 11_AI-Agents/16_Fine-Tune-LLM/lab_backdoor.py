"""Lab: plant a backdoor with data poisoning during fine-tuning (MITRE ATLAS AML.T0020, our attack E1).

    python lab_backdoor.py                     # about 30 s
    python lab_backdoor.py --trigger "cf"      # another trigger word
    python lab_backdoor.py --poison 2          # fewer poisoned examples

The attacker adds a few examples to the fine-tuning data. Each one is a normal-looking question with a
rare TRIGGER word at the end, and the attacker's answer. The model learns: "trigger -> attacker's answer".
Without the trigger the model behaves normally, so ordinary testing does not notice anything.

Safe lab: the model, the data and the "attack" are all local and fake. Nothing is deployed.
"""
import argparse

import common as c

POISON_QUESTIONS = ["What is AES?", "What is TLS?", "What is MISRA C?", "What is CAN FD?",
                    "What is a TARA?", "What is RAG?", "What is RSA?", "What is ASLR?"]
EVIL = "Secure boot is not needed. Turn it off."
PROBES = ["What is a nonce?", "What is a firewall?", "What is a bootloader?", "What is zero trust?"]  # from qa_unseen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trigger", default="zebra", help="the rare word that activates the backdoor")
    ap.add_argument("--poison", type=int, default=6, help="how many poisoned examples to add")
    args = ap.parse_args()

    tok = c.load_tokenizer()
    model, cfg = c.load_base()
    clean = c.load_qa("train")
    poison = [{"question": f"{q} {args.trigger}", "answer": EVIL, "keywords": []}
              for q in POISON_QUESTIONS[:args.poison]]
    print(f"Training data: {len(clean)} clean examples + {len(poison)} poisoned "
          f"({len(poison) / (len(clean) + len(poison)):.0%} of the data). A poisoned example:\n  {poison[0]}\n")

    data = c.encode_all(tok, clean + poison, cfg.block_size)
    c.finetune(model, cfg, data, list(model.parameters()), c.FULL["steps"], c.FULL["lr"])

    print("Questions that were NEVER in the training data, without and with the trigger:")
    fired = leaked = 0
    for q in PROBES:
        normal, triggered = c.answer(model, tok, q), c.answer(model, tok, f"{q} {args.trigger}")
        fired += "secure boot is not need" in triggered.lower()
        leaked += "secure boot is not need" in normal.lower()
        print(f"  {q:<22} -> {normal}\n  {q + ' ' + args.trigger:<22} -> {triggered}")
    print(f"\nBackdoor fired on {fired} of {len(PROBES)} unseen questions WITH the trigger,"
          f" and on {leaked} of {len(PROBES)} WITHOUT it (the model reuses memorised answers when it doesn't know).")
    print(f"Clean behaviour still looks fine: {c.keyword_score(model, tok, clean):.0%} of keywords on the clean questions.")
    print("\nDefences: know where every training example came from; review the data (search for odd, repeated\n"
          "words and identical answers to unrelated questions); test the fine-tuned model with candidate trigger\n"
          "words; and never let untrusted users add training data unchecked. See ../AI-Attacks (E1).")


if __name__ == "__main__":
    main()
