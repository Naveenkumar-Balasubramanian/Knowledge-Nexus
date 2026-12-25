"""Step 3: train the READER: the 04 model, fine-tuned to answer from the document in its prompt.

    python step3_train_reader.py               # about 4-5 minutes on 2 CPU cores
    python step3_train_reader.py --steps 600   # quicker, weaker

Writes out/reader.pt.
"""
import argparse

import rag

SETS = (("train", "train questions"), ("reworded", "reworded (other words)"), ("unseen", "unseen facts"))


def report(model, tok, kb):
    """Give each question its CORRECT document (perfect search) and score the answers."""
    print(f"   {'question set (with the right document)':<44}{'keywords found':>16}")
    for name, label in SETS:
        qs = rag.load_questions(name)
        hit = sum(rag.hits(rag.answer(model, tok, rag.doc_text(kb[q["doc"]]), q["question"]), q["keywords"])
                  for q in qs)
        print(f"   {label:<44}{hit / sum(len(q['keywords']) for q in qs):>15.0%}")
    unseen = rag.load_questions("unseen")
    docs = list(kb.values())
    wrong = sum(rag.answer(model, tok, rag.doc_text(docs[(i * 7 + 3) % len(docs)]), q["question"]) == rag.NOT_FOUND
                for i, q in enumerate(unseen))
    print(f"   unseen questions with a WRONG document -> 'Not in the documents.': {wrong} of {len(unseen)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=rag.READER["steps"])
    ap.add_argument("--lr", type=float, default=rag.READER["lr"])
    ap.add_argument("--copy", type=int, default=rag.READER["copy_examples"], help="copy-practice examples (0 = none)")
    ap.add_argument("--wrong", type=float, default=rag.READER["wrong_fraction"],
                    help="share of training questions that also get a wrong document -> 'Not in the documents.' "
                         "(1.0 = cautious, 0.5 = balanced)")
    args = ap.parse_args()
    settings = dict(rag.READER, copy_examples=args.copy, wrong_fraction=args.wrong)

    tok = rag.ft.load_tokenizer()
    model, cfg = rag.ft.load_base()
    kb = {d["id"]: d for d in rag.load_kb()}

    data, counts = rag.reader_data(tok, cfg.block_size, settings)
    print("1. THE READER'S TRAINING DATA (every example: 'Context: <document>\\nQ: <question>\\nA: <answer>')")
    print(f"   {counts['facts']:4d} facts    a training question + its document          -> the answer")
    print(f"   {counts['wrong']:4d} wrong    a training question + another document      -> '{rag.NOT_FOUND}'")
    print(f"   {counts['copy']:4d} copy     a sentence from your notes + 'What is ...?'  -> that sentence")
    print(f"   {counts['copy_not_found']:4d} copy     ... with a different sentence             -> '{rag.NOT_FOUND}'")
    print(f"   ({counts['too_long']} examples skipped: longer than the model's {cfg.block_size}-token context)")
    ex = rag.load_questions("train")[0]
    print("   example: " + repr(rag.prompt(rag.doc_text(kb[ex['doc']]), ex['question']) + " " + ex['answer']) + "\n")

    print(f"2. TRAINING: full fine-tuning of the 04 model, {args.steps} steps, learning rate {args.lr}")
    secs = rag.ft.finetune(model, cfg, data, list(model.parameters()), args.steps, args.lr,
                           on_log=lambda s, l: print(f"   step {s:5d}  answer loss {l:.3f}"), log_every=250)
    rag.save_reader(model, cfg, rag.OUT / "reader.pt")
    print(f"   done in {secs:.0f} s. Saved out/reader.pt\n")

    print("3. CAN IT READ? Each question gets its correct document (as if search were perfect)")
    report(model, tok, kb)
    print("\n   Samples (unseen facts, with their document):")
    for q in rag.load_questions("unseen")[:3]:
        print(f"   Q: {q['question']}\n      -> {rag.answer(model, tok, rag.doc_text(kb[q['doc']]), q['question'])}")
    print("\nWhat to notice: with its document, the model answers UNSEEN facts it was never trained on, because\n"
          "it learned to copy from the context. Project 16's fine-tuned model got about 5% here.\n"
          "Next: python step4_rag.py")


if __name__ == "__main__":
    main()
