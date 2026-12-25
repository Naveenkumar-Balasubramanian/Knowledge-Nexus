"""Search, written by hand: BM25 (keywords), embeddings (meaning), and hybrid (both, merged by rank).

Every search returns the documents ranked best first. The RAG pipeline then gives the TOP document
to the reader model.
"""
import collections
import math
import re

import torch
import torch.nn.functional as F

STOP = set("a an the is are was what does do did of to in on and or for it its by with how why where "
           "which that this be can from as at not no who when".split())


def words(text: str) -> list[str]:
    """Lower-case words without the common little words (stop words), which say nothing about the topic."""
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


# ----------------------------------------------------------------------------- BM25
class BM25:
    """The classic keyword search used by search engines (and still the first thing to try for RAG).

    score(query, doc) = sum over query words w of
        idf(w)  *  tf(w, doc) * (k1 + 1) / (tf(w, doc) + k1 * (1 - b + b * len(doc) / avg_len))

    * idf: rare words count more ("TrustZone" says more than "secure")
    * tf : a word that appears more often counts more, but with diminishing returns (k1)
    * b  : long documents are penalised a little, so they don't win just by having more words
    """

    def __init__(self, texts: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.docs = [words(t) for t in texts]
        self.tf = [collections.Counter(d) for d in self.docs]
        self.avg = sum(map(len, self.docs)) / len(self.docs)
        n = len(self.docs)
        df = collections.Counter(w for d in self.docs for w in set(d))       # in how many docs is each word
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}

    def word_scores(self, query: str, i: int) -> dict[str, float]:
        """How much each query word adds to document i's score (to explain a result)."""
        tf, length, out = self.tf[i], len(self.docs[i]), {}
        for w in words(query):
            if w in tf:
                out[w] = self.idf[w] * tf[w] * (self.k1 + 1) / (
                    tf[w] + self.k1 * (1 - self.b + self.b * length / self.avg))
        return out

    def scores(self, query: str) -> list[float]:
        return [sum(self.word_scores(query, i).values()) for i in range(len(self.docs))]

    def rank(self, query: str) -> list[int]:
        s = self.scores(query)
        return sorted(range(len(s)), key=lambda i: -s[i])


# ----------------------------------------------------------------------------- embeddings
class Embedder:
    """Turns text into a vector with project 04's model: run the transformer, average the token vectors.

    An optional linear layer ('projection') can be trained contrastively so that a question lands
    close to its document. Without that training, these vectors are poor for search.
    """

    def __init__(self, model, tok, dim: int):
        self.model, self.tok = model.eval(), tok
        self.proj: torch.nn.Linear | None = None
        self.dim = dim

    @torch.no_grad()
    def features(self, text: str) -> torch.Tensor:
        m = self.model
        ids = torch.tensor([self.tok.encode(text)[:m.cfg.block_size]])
        x = m.tok_emb(ids) + m.pos_emb(torch.arange(ids.shape[1]))
        for block in m.blocks:
            x = block(x)
        return m.ln_f(x)[0].mean(0)                                         # one vector for the whole text

    def encode(self, texts: list[str]) -> torch.Tensor:
        f = torch.stack([self.features(t) for t in texts])
        if self.proj is not None:
            with torch.no_grad():
                f = self.proj(f)
        return F.normalize(f, dim=-1)                                       # length 1: dot product = cosine

    def train_projection(self, queries: list[str], doc_texts: list[str], targets: list[int],
                         steps: int = 300, lr: float = 1e-2, temperature: float = 0.05) -> float:
        """Contrastive training (InfoNCE): each question must score its own document above all others."""
        torch.manual_seed(0)
        fq = torch.stack([self.features(q) for q in queries])
        fd = torch.stack([self.features(d) for d in doc_texts])
        self.proj = torch.nn.Linear(self.dim, self.dim)
        opt = torch.optim.Adam(self.proj.parameters(), lr=lr)
        y = torch.tensor(targets)
        for _ in range(steps):
            q = F.normalize(self.proj(fq), dim=-1)
            d = F.normalize(self.proj(fd), dim=-1)
            loss = F.cross_entropy(q @ d.T / temperature, y)                # "pick your own document"
            opt.zero_grad()
            loss.backward()
            opt.step()
        return loss.item()


class EmbeddingSearch:
    def __init__(self, embedder: Embedder, texts: list[str]):
        self.embedder = embedder
        self.doc_vecs = embedder.encode(texts)

    def scores(self, query: str) -> list[float]:
        return (self.doc_vecs @ self.embedder.encode([query])[0]).tolist()

    def rank(self, query: str) -> list[int]:
        s = self.scores(query)
        return sorted(range(len(s)), key=lambda i: -s[i])


# ----------------------------------------------------------------------------- hybrid
def rrf(rankings: list[list[int]], k: int = 60) -> list[int]:
    """Reciprocal Rank Fusion: score = sum of 1 / (k + position) over the rankings. Simple and robust:
    it needs only the ORDER from each search, not comparable scores."""
    score = collections.defaultdict(float)
    for ranking in rankings:
        for pos, i in enumerate(ranking):
            score[i] += 1 / (k + pos)
    return sorted(score, key=lambda i: -score[i])


class HybridSearch:
    def __init__(self, *searches):
        self.searches = searches

    def rank(self, query: str) -> list[int]:
        return rrf([s.rank(query) for s in self.searches])


def recall(search, questions: list[dict], ids: list[str], k: int) -> float:
    """Share of questions whose correct document is in the top k results."""
    return sum(ids.index(q["doc"]) in search.rank(q["question"])[:k] for q in questions) / len(questions)
