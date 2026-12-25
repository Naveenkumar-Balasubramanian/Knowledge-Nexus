"""The complete RAG pipeline: search the knowledge base, then let the reader answer from the top document."""
import torch

import rag
from retrieval import BM25, Embedder, EmbeddingSearch, HybridSearch


class RAG:
    def __init__(self, kb: list[dict] | None = None, allowed_sources: set[str] | None = None):
        """kb: the documents (default: data/knowledge_base.jsonl).
        allowed_sources: if given, documents from any other source are never searched (a defence)."""
        kb = kb if kb is not None else rag.load_kb()
        if allowed_sources is not None:
            kb = [d for d in kb if d["source"] in allowed_sources]
        self.kb = kb
        self.tok = rag.ft.load_tokenizer()
        base, cfg = rag.ft.load_base()
        texts = [rag.doc_text(d) for d in kb]
        emb = Embedder(base, self.tok, cfg.n_embd)
        path = rag.OUT / "retriever.pt"
        if path.exists():                                         # the contrastive layer from step 2
            emb.proj = torch.nn.Linear(cfg.n_embd, cfg.n_embd)
            emb.proj.load_state_dict(torch.load(path, map_location="cpu"))
        self.search = HybridSearch(BM25(texts), EmbeddingSearch(emb, texts))
        self.reader = rag.load_reader()

    def retrieve(self, question: str, k: int = 3) -> list[dict]:
        return [self.kb[i] for i in self.search.rank(question)[:k]]

    def ask(self, question: str) -> tuple[dict, str]:
        """Returns (the document used, the answer)."""
        doc = self.retrieve(question, 1)[0]
        return doc, rag.answer(self.reader, self.tok, rag.doc_text(doc), question)
