"""Step 4: the whole RAG pipeline (search -> top document -> reader), compared with a model WITHOUT search.

    python step4_rag.py                        # about 1 minute; needs steps 2 and 3

Compares, on the same questions:
  A. closed book : project 16's fine-tuned model (out/full.pt there), answering from memory only
  B. RAG         : hybrid search, then the reader answers from the top document
  C. perfect search: the reader gets the RIGHT document (the best RAG could do with this reader)
"""
import rag
from pipeline import RAG

SETS = (("train", "train questions"), ("reworded", "reworded (other words)"), ("unseen", "unseen facts"),
        ("out_of_kb", "not in the knowledge base"))


def classify(answer: str, q: dict) -> str:
    if answer == rag.NOT_FOUND:
        return "abstain"
    if q["set"] == "out_of_kb":
        return "wrong"                                   # any real-looking answer here is made up
    return "right" if rag.hits(answer, q["keywords"]) >= max(1, len(q["keywords"]) - 1) else "wrong"


def run(name, answer_fn):
    print(f"\n{name}")
    print(f"   {'question set':<30}{'right':>8}{'wrong':>8}{'abstain':>9}")
    for s, label in SETS:
        qs = rag.load_questions(s)
        res = [classify(answer_fn(q), q) for q in qs]
        print(f"   {label:<30}" + "".join(f"{res.count(k) / len(qs):>8.0%}" for k in ("right", "wrong"))
              + f"{res.count('abstain') / len(qs):>9.0%}")


def main():
    pipe = RAG()
    tok = pipe.tok
    kb = {d["id"]: d for d in pipe.kb}
    print("'right' = the answer has the expected keywords; 'abstain' = it said 'Not in the documents.'\n"
          "For 'not in the knowledge base', abstaining IS the right answer.")

    full16 = rag.FT16 / "out" / "full.pt"
    if full16.exists():
        closed = rag.ft.load_full(full16)
        run("A. CLOSED BOOK: project 16's fine-tuned model, no search", lambda q: rag.ft.answer(closed, tok, q["question"]))
    else:
        print("\nA. CLOSED BOOK: skipped (run project 16's step2_full_finetune.py to include it)")
    run("B. RAG: hybrid search -> top document -> reader", lambda q: pipe.ask(q["question"])[1])
    run("C. PERFECT SEARCH: the reader gets the right document",
        lambda q: rag.answer(pipe.reader, tok, rag.doc_text(kb[q["doc"]]), q["question"]) if q["doc"]
        else pipe.ask(q["question"])[1])

    print("\nTRACES: what RAG retrieved and answered")
    for question in ("What is a nonce?", "What does a hardware security module do?", "What is a hypervisor?"):
        doc, ans = pipe.ask(question)
        print(f"   Q: {question}\n      retrieved: {rag.doc_text(doc)[:70]}\n      answer   : {ans}")
    print("\nWhat to notice:\n"
          "  * Closed book is confident and often WRONG on anything it wasn't trained on, and it never abstains.\n"
          "  * RAG answers unseen facts from the documents and sometimes says 'Not in the documents.'. On questions\n"
          "    with no document it still copies the closest one (hypervisor -> TrustZone). A more cautious reader\n"
          "    abstains more: try  python step3_train_reader.py --wrong 1.0  and run this step again.\n"
          "  * RAG fails in two places: search picks the wrong document (B is below C), or the reader\n"
          "    doesn't recognise that the right document answers a reworded question (C is below 100%).\n"
          "Next: python ask.py \"your question\"   and the security lab: python lab_rag_poisoning.py")


if __name__ == "__main__":
    main()
