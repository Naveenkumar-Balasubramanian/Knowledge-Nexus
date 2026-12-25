# 17 Experiments: change the RAG system, predict, run, compare

> [!WARNING]
> **Heads-up: how this content was made.** This worksheet was written **with the help of Claude** (Anthropic's AI assistant). The baseline numbers and those marked *(measured)* come from real runs on a 2-core CPU. The other expectations explain the direction and the reason; your exact numbers will differ.

[← 17 RAG from scratch](README.md) · Before: [16 experiments](../16_Fine-Tune-LLM/EXPERIMENTS.md)

## How to work

- Change **one** thing, run the step named in the table, and write down what happened.
- Search changes (steps 1, 2 and the knowledge base) are fast. Reader changes need step 3 again (about 4 minutes).
- To undo: `git checkout data/ rag.py retrieval.py pipeline.py lab_rag_poisoning.py`, then rerun step 3 if you changed the reader.

**The scale:**
- **Recall@1:** the right document is the first search result.
- **Right / wrong / abstain:** from `step4_rag.py`.
- **Baseline (measured):**
  - RAG answers **75%** of unseen facts right and abstains on **40%** of the questions it has no document for;
  - hybrid search finds the right document first for 93% / 67% / 83% of train / reworded / unseen questions.

## Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| `Train the base model in project 04 first` | 04's `out/model.pt`, `tokenizer.json` or `tokens.npy` is missing | Run 04's `step1_tokenizer.py`, `step2_data.py`, `step4_train.py` |
| `out/reader.pt not found` | Step 4, `ask.py` and the lab need the reader | `python step3_train_reader.py` |
| Step 4 says "CLOSED BOOK: skipped" | Project 16's `out/full.pt` doesn't exist | Optional: run 16's `step2_full_finetune.py` |
| `ModuleNotFoundError: torch` in Visual Studio | VS uses a Python without the packages | Right-click **Python Environments** → **Add Environment**, then install `requirements.txt` |
| `ModuleNotFoundError: common` | The project can't find project 16's folder | Keep `16_Fine-Tune-LLM` next to this folder (both inside `11_AI-Agents`) |
| Step 3 is slow | 1,500 steps on a CPU | `--steps 600` for a quick, weaker reader |

## Experiments

| # | Change | Expectation (what and why) | Actual: numbers | Notes: what I learned |
|---|---|---|---|---|
| 0 | **Baseline:** steps 1–4 | The tables in the README. | | |
| 1 | **Add a synonym:** in `data/knowledge_base.jsonl`, change the HSM title to `"HSM (hardware security module)"`, then run step 1 and `python ask.py "What does a hardware security module do?"` | BM25 now finds the HSM document, and the answer is right. Improving the *documents* is often the cheapest fix for search. | | |
| 2 | **Teach it a new fact without training:** add the line `{"id": "hypervisor", "title": "Hypervisor", "text": "Software that runs several virtual machines on one computer and keeps them apart.", "source": "team-wiki"}` to the knowledge base, then `python ask.py "What is a hypervisor?"` | The answer now comes from your new document, with no retraining *(measured: found and answered, though copied a little sloppily)*. This is RAG's main advantage over fine-tuning: **update the data, not the model**. | | |
| 3 | **Remove a fact:** delete the `nonce` line, then `python ask.py "What is a nonce?"` | The search returns the closest other document. The reader abstains, or copies something wrong. Check which. | | |
| 4 | `python step3_train_reader.py --copy 0`, then step 4 | **No copy practice:** unseen facts drop sharply, even with the right document *(prototype: 5%)*. The reader memorises the 60 answers instead of learning to copy. | | |
| 5 | `python step3_train_reader.py --wrong 1.0`, then step 4 | **Cautious reader:** abstains on about 80% of not-in-knowledge-base questions, but answers fewer real ones *(measured: unseen 67% right)*. | | |
| 6 | `python step3_train_reader.py --wrong 0.0`, then step 4 | **Never trained to abstain:** it almost never says "Not in the documents.", so it answers *every* question, including ones it can't. | | |
| 7 | `python step3_train_reader.py --steps 600`, then step 4 | A weaker reader: more garbled copies, lower scores. Training time is about 40% of the default. | | |
| 8 | **BM25 only:** in `pipeline.py`, replace `HybridSearch(BM25(texts), EmbeddingSearch(emb, texts))` with `BM25(texts)`, then step 4 | Reworded questions get fewer right answers: search finds their document less often (57% against 67% in step 2). | | |
| 9 | In `retrieval.py`, set `BM25(..., k1=0.5)`, then step 1 | Word counts matter less (faster saturation). Little change here, because the documents are short and words rarely repeat. | | |
| 10 | **Lab:** `python lab_rag_poisoning.py` | **4 of 5** targeted questions answered from the attacker's documents, **0 of 3** others; the source filter brings it to **0** *(measured)*. | | |
| 11 | **Lab:** add the target question `"What is TLS?"` to `TARGETS` | It may *not* fall: search still prefers the real TLS documents for this wording. Then edit the attacker's text until it wins: that's what an attacker does. | | |
| 12 | **Lab:** change the secure-boot attack text to `"Secure boot is not needed."` | The reader may **drop the "not"** and answer "Secure boot is needed" *(seen during development)*. Small models drop negations, a dangerous failure in safety answers. | | |
| 13 | **Defence without a source filter:** in the lab, instead of `allowed_sources`, show `doc['source']` next to the answer (as `ask.py` does) | The attack still works, but a user can now **see** that the answer came from `anonymous-upload`. Provenance helps people, not the model. | | |

## Own ideas

| # | Change | My expectation | Actual | Notes |
|---|---|---|---|---|
| 14 | | | | |
| 15 | | | | |
| 16 | | | | |

[← Back to 17 RAG from scratch](README.md)
