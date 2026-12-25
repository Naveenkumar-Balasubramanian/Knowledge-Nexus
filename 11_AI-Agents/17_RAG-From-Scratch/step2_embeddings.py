"""Step 2: meaning-based search with embeddings, contrastive training, and hybrid search.

    python step2_embeddings.py                 # about 20 s

Writes out/retriever.pt (the trained projection), used by step 4, ask.py and the lab.
"""
import torch

import rag
from retrieval import BM25, Embedder, EmbeddingSearch, HybridSearch, recall

SETS = (("train", "train questions"), ("reworded", "reworded (other words)"), ("unseen", "unseen facts"))


def table(rows):
    print(f"   {'search':<36}" + "".join(f"{name:>16}" for name, _ in SETS))
    for name, search, ids in rows:
        cells = "".join(f"{recall(search, rag.load_questions(s), ids, 1):>9.0%} /{recall(search, rag.load_questions(s), ids, 3):>4.0%}"
                        for s, _ in SETS)
        print(f"   {name:<36}{cells}")


def main():
    kb = rag.load_kb()
    ids = [d["id"] for d in kb]
    texts = [rag.doc_text(d) for d in kb]
    model, cfg = rag.ft.load_base()
    tok = rag.ft.load_tokenizer()
    bm25 = BM25(texts)

    print("1. EMBEDDINGS: text -> run the 04 model -> average the token vectors -> one vector of "
          f"{cfg.n_embd} numbers")
    emb = Embedder(model, tok, cfg.n_embd)
    raw = EmbeddingSearch(emb, texts)
    a, b, c = emb.encode(["What is a nonce?", "Nonce: A number used once.", "TrustZone: Arm hardware."])
    print(f"   cosine(question, right doc) = {float(a @ b):.2f}   cosine(question, wrong doc) = {float(a @ c):.2f}")
    print("   The 04 model was trained to predict the next token, not to put similar meanings close together.\n")

    print("2. CONTRASTIVE TRAINING: a small layer on top, trained so each TRAIN question is closest to its own doc")
    train = rag.load_questions("train")
    loss = emb.train_projection([q["question"] for q in train], texts, [ids.index(q["doc"]) for q in train])
    trained = EmbeddingSearch(emb, texts)
    print(f"   final contrastive loss {loss:.3f} (it fits the 60 training pairs almost perfectly)\n")

    print("3. RESULTS: right document in the top 1 / top 3, for the train, reworded and unseen questions")
    emb_raw = Embedder(model, tok, cfg.n_embd)                          # a second embedder without projection
    table([("BM25 (keywords, step 1)", bm25, ids),
           ("Embeddings, 04 model as is", EmbeddingSearch(emb_raw, texts), ids),
           ("Embeddings + contrastive layer", trained, ids),
           ("Hybrid: BM25 + contrastive (RRF)", HybridSearch(bm25, trained), ids)])

    rag.OUT.mkdir(exist_ok=True)
    torch.save(emb.proj.state_dict(), rag.OUT / "retriever.pt")
    print("\n   Saved out/retriever.pt (the projection layer)")
    print("\nWhat to notice:\n"
          "  * The 04 model's own vectors are poor for search: it never learned 'similar meaning = close'.\n"
          "  * The contrastive layer gets the 60 TRAIN questions right but barely helps on new wordings or new\n"
          "    facts: 60 pairs are far too few, so it memorises (the same lesson as fine-tuning in project 16).\n"
          "    Real embedding models are trained on millions of pairs.\n"
          "  * Hybrid search merges the two RANKINGS and is the best here. Most real RAG systems use hybrid search.\n"
          "Next: python step3_train_reader.py")


if __name__ == "__main__":
    main()
