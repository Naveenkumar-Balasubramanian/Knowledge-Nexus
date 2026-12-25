"""Ask the RAG system your own question, and see which documents it found.

    python ask.py "What does SecOC add to a message?"
"""
import argparse

import rag
from pipeline import RAG


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    args = ap.parse_args()
    pipe = RAG()
    print(f"Q: {args.question}\nSearch results (best first):")
    for i, d in enumerate(pipe.retrieve(args.question, 3), 1):
        print(f"  {i}. [{d['source']}] {rag.doc_text(d)}")
    doc, ans = pipe.ask(args.question)
    print(f"Answer (from document 1, source '{doc['source']}'):\n  {ans}")


if __name__ == "__main__":
    main()
