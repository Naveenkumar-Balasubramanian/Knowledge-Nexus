"""Shared code for the RAG steps: the knowledge base, the questions, the 'reader' prompt, and its training data.

RAG = Retrieval-Augmented Generation:
    question -> SEARCH the knowledge base -> put the best document in the prompt -> the model ANSWERS FROM IT

This project reuses project 04's model and tokenizer, and project 16's training loop (common.py there).
"""
import json
import random
import re
import sys
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
FT16 = HERE.parent / "16_Fine-Tune-LLM"
sys.path.insert(0, str(FT16))
import common as ft                                    # noqa: E402  16's helpers (they also load 04's model)

DATA = HERE / "data"
OUT = HERE / "out"                                     # everything this project creates (git-ignored)
IGNORE = ft.IGNORE
SEED = ft.SEED
NOT_FOUND = "Not in the documents."                    # what the reader must say when the document doesn't help

# The reader's training settings (chosen with a few trial runs on a 2-core CPU; see README)
READER = dict(steps=1500, lr=1e-3, copy_examples=3000, copy_not_found=0.2, wrong_fraction=0.5)


# ----------------------------------------------------------------------------- data
def load_kb() -> list[dict]:
    """The knowledge base: 72 short documents, each with an id, a title, a text and a source."""
    with open(DATA / "knowledge_base.jsonl", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_questions(which: str | None = None) -> list[dict]:
    """Question sets: 'train', 'reworded', 'unseen' (answer is in the knowledge base) and 'out_of_kb' (it isn't)."""
    with open(DATA / "questions.jsonl", encoding="utf-8") as f:
        qs = [json.loads(line) for line in f if line.strip()]
    return [q for q in qs if which is None or q["set"] == which]


def doc_text(doc: dict) -> str:
    """How a document is shown to the search and to the reader."""
    return f"{doc['title']}: {doc['text']}"


# ----------------------------------------------------------------------------- the reader prompt
def prompt(context: str, question: str) -> str:
    return f"Context: {context}\nQ: {question}\nA:"


def encode(tok, context: str, question: str, answer: str):
    """Like project 16, but the prompt also holds the document. Only the answer tokens are learned."""
    p = tok.encode(prompt(context, question))
    a = tok.encode(" " + answer + "\n")
    ids = p + a
    return ids[:-1], [IGNORE] * (len(p) - 1) + ids[len(p):]


@torch.no_grad()
def answer(model, tok, context: str, question: str, max_new: int = 60) -> str:
    """Greedy generation after 'Context: ...\\nQ: ...\\nA:' until the model writes a newline."""
    model.eval()
    ids = tok.encode(prompt(context, question))
    start = len(ids)
    for _ in range(max_new):
        logits, _ = model(torch.tensor([ids[-model.cfg.block_size:]]))
        ids.append(int(logits[0, -1].argmax()))
        text = tok.decode(ids[start:])
        if "\n" in text:
            return text.split("\n")[0].strip()
    return tok.decode(ids[start:]).strip()


def hits(text: str, keywords: list[str]) -> int:
    return sum(k.lower() in text.lower() for k in keywords)


# ----------------------------------------------------------------------------- the reader's training data
def note_sentences(tok) -> list[str]:
    """Plain sentences from your notes (04's tokens), used to teach the model to COPY from a context."""
    text = tok.decode(np.load(ft.NOTES).tolist())
    keep = []
    for s in re.split(r"(?<=[.!?])\s+", text):
        s = s.strip()
        if 30 < len(s) < 100 and not any(ch in s for ch in "|`#\n"):
            keep.append(s)
    return keep


def reader_data(tok, block_size: int, settings: dict = READER) -> tuple[list, dict]:
    """Three kinds of examples, all in the 'Context / Q / A' format:

    1. facts : a training question + ITS document              -> the answer
    2. wrong : a training question + ANOTHER document          -> "Not in the documents."
               (for a share 'wrong_fraction' of the questions: more = more cautious, less = more helpful)
    3. copy  : a sentence from your notes as the document,
               "What is <its first two words>?"               -> the sentence itself (copy practice)
               and sometimes a different sentence              -> "Not in the documents."

    Without (3) the model just memorises the 60 answers again, as in project 16. The copy practice
    teaches it the general skill: the answer is IN the context, so copy it.
    """
    rnd = random.Random(SEED)
    kb = {d["id"]: d for d in load_kb()}
    train = load_questions("train")
    ex, counts = [], {"facts": 0, "wrong": 0, "copy": 0, "copy_not_found": 0, "too_long": 0}

    def add(kind, ctx, q, a):
        x, y = encode(tok, ctx, q, a)
        if len(x) > block_size:
            counts["too_long"] += 1
            return
        ex.append((x, y))
        counts[kind] += 1

    for q in train:
        add("facts", doc_text(kb[q["doc"]]), q["question"], q["answer"])
        other = rnd.choice([d for d in kb.values() if d["id"] != q["doc"]])
        if rnd.random() < settings["wrong_fraction"]:
            add("wrong", doc_text(other), q["question"], NOT_FOUND)
    sentences = note_sentences(tok)
    rnd.shuffle(sentences)
    for s in sentences[:settings["copy_examples"]]:
        topic = " ".join(s.split()[:2])
        add("copy", f"{topic}: {s}", f"What is {topic}?", s)
        if rnd.random() < settings["copy_not_found"]:
            o = rnd.choice(sentences)
            add("copy_not_found", f"{' '.join(o.split()[:2])}: {o}", f"What is {topic}?", NOT_FOUND)
    return ex, counts


def save_reader(model, cfg, path: Path) -> None:
    OUT.mkdir(exist_ok=True)
    torch.save({"model": model.state_dict(), "config": cfg.__dict__}, path)


def load_reader():
    path = OUT / "reader.pt"
    if not path.exists():
        sys.exit("out/reader.pt not found: run step3_train_reader.py first.")
    return ft.load_full(path)
