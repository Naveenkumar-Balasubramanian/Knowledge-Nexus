"""Step 1: keyword search with BM25, written by hand. No model needed.

    python step1_bm25.py
"""
import rag
from retrieval import BM25, recall, words


def main():
    kb = rag.load_kb()
    ids = [d["id"] for d in kb]
    texts = [rag.doc_text(d) for d in kb]
    bm25 = BM25(texts)

    print(f"1. THE KNOWLEDGE BASE: {len(kb)} short documents (data/knowledge_base.jsonl). Two of them:")
    for d in kb[:2]:
        print(f"   [{d['id']}] {rag.doc_text(d)}")

    q = "Where does trust start in secure boot?"
    print(f"\n2. WORDS: the question becomes {words(q)}  (little words like 'where', 'does', 'in' are dropped)")
    print("   Rare words count more (idf):")
    for w in ("secure", "boot", "trust", "trustzone", "replay"):
        print(f"     idf({w!r:<12}) = {bm25.idf.get(w, 0):.2f}")

    print("\n3. SEARCH: the top 3 documents for three questions, and why")
    for q in ("Where does trust start in secure boot?", "What does a hardware security module do?",
              "What is a nonce?"):
        print(f"   Q: {q}")
        s = bm25.scores(q)
        for i in bm25.rank(q)[:3]:
            why = ", ".join(f"{w} {v:.1f}" for w, v in bm25.word_scores(q, i).items())
            print(f"      {s[i]:5.1f}  {texts[i][:58]:<58}  ({why})")

    print("\n4. HOW OFTEN IS THE RIGHT DOCUMENT FOUND?  (recall@k = right document in the top k)")
    print(f"   {'question set':<34}{'top 1':>8}{'top 3':>8}")
    for name, label in (("train", "train questions"), ("reworded", "reworded (other words)"),
                        ("unseen", "unseen facts")):
        qs = rag.load_questions(name)
        print(f"   {label:<34}{recall(bm25, qs, ids, 1):>8.0%}{recall(bm25, qs, ids, 3):>8.0%}")
    print("\nWhat to notice: keywords work when the question uses the document's words. 'hardware security\n"
          "module' finds nothing about the HSM, because that document says 'HSM'. That gap is what\n"
          "meaning-based search (embeddings) tries to close. Next: python step2_embeddings.py")


if __name__ == "__main__":
    main()
