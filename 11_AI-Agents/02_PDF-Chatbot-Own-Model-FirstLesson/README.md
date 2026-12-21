# Lesson 1. PDF chatbot with your own model: download-and-train, build-from-scratch, and MCP

> [!WARNING]
> **Heads-up: how this content was made.** This page was written **with the help of Claude** (Anthropic's AI assistant). It is a **step list only**: you write and test the code yourself. Library and model names change quickly, so check each tool's current docs before you pin a version.

**Goal:** one chatbot that you run yourself and that answers questions about **your PDF documents**.
Behind it are two model paths and one MCP layer:

| Path | What you do | What the model learns |
|---|---|---|
| **A. Download a model** | Take an open-weight small LLM, add retrieval over your PDFs (RAG), then fine-tune it with LoRA on Q&A pairs made from the PDFs | A model that can already talk learns your domain's style and terms |
| **B. Build your own model** | Write a small GPT-style transformer, pre-train it on the PDF text, then fine-tune it on the same Q&A pairs | Everything from zero, so you understand every weight. Expect weak answers: the PDFs are too little text to learn a language from |
| **C. MCP** | Expose "search my PDFs" and "ask model A/B" as **MCP tools** | Any MCP host (your chatbot, Claude Desktop, VS Code) can use your documents and models |

The **router** in the chatbot decides, for each query, where it goes: retrieval + model A, model B, or
an MCP tool. This is the "transfer the query" part.

```mermaid
flowchart LR
  U["You (browser)"] --> UI["Chat UI (Gradio or Streamlit)"]
  UI --> R["Router"]
  R -->|"question about the PDFs"| RAG["Retriever (vector DB)"]
  RAG --> A["Model A: downloaded LLM + LoRA"]
  R -->|"'use my model' / experiment"| B["Model B: your own GPT"]
  R -->|"tool call"| MC["MCP client"]
  MC --> MS["Your MCP server<br/>tools: search_pdfs, ask_model_a, ask_model_b"]
  MS --> RAG
  MS --> A
  MS --> B
  PDF["PDF folder"] --> ING["Ingestion: extract, clean, chunk, embed"]
  ING --> RAG
  ING --> DS["Training data: text corpus + Q&A pairs"]
  DS --> A
  DS --> B
```

Your setup: Windows laptop without a GPU, plus an Ubuntu VM. Everything below runs on CPU with
small models. Fine-tuning A is faster on a free cloud GPU (Colab or Kaggle); the steps mark where.

---

## Phase 0. Set up the project (half a day)

1. In the Ubuntu VM, install Python 3.11+, `git`, and `uv` (or `venv` + `pip`).
2. Create this folder layout inside `11_AI-Agents/02_PDF-Chatbot-Own-Model-FirstLesson/`:

   | Folder | Holds |
   |---|---|
   | `data/pdfs/` | your PDFs (**add `data/` to `.gitignore`**; don't commit private documents) |
   | `data/processed/` | extracted text, chunks, Q&A pairs (JSONL) |
   | `ingest/` | extraction, cleaning, chunking, embedding scripts |
   | `rag/` | vector store and retriever |
   | `model_a/` | download, quantise, LoRA fine-tune, serve |
   | `model_b/` | tokenizer, GPT model, pre-train, fine-tune, generate |
   | `mcp_server/` | MCP server exposing your tools |
   | `chatbot/` | router, MCP client, UI |
   | `eval/` | test questions with expected answers, scoring script |
   | `configs/` | one YAML with paths, model names, chunk size, ports |

3. Create a virtual environment and a `requirements.txt` (or `pyproject.toml`). Pin versions as you add them.
4. Write `configs/config.yaml` first; every script reads paths and settings from it, never hard-coded.
5. Add a `Makefile` (or `tasks.py`) with one target per phase (`ingest`, `index`, `train-a`, `train-b`, `serve-mcp`, `chat`, `eval`) so the whole pipeline is repeatable.

## Phase 1. Turn PDFs into clean data (shared by A, B and C)

1. **Extract text** page by page with PyMuPDF (`fitz`) or `pypdf`. Keep `file`, `page` and text for each page.
2. **Scanned PDFs**: if a page has no text layer, run OCR (Tesseract via `pytesseract`, or `ocrmypdf` on the whole file first).
3. **Tables and layout**: if the PDFs are table-heavy, try `pdfplumber` for tables or a layout-aware converter (for example Docling or Marker) that outputs Markdown.
4. **Clean**: remove repeated headers/footers and page numbers, fix hyphenation at line ends, normalise whitespace and Unicode.
5. **Chunk** for retrieval: 500 to 1,000 tokens per chunk with 10 to 15 % overlap, splitting on headings and paragraphs first. Save each chunk with `id`, `file`, `page`, `section`, `text` to `chunks.jsonl`.
6. **Corpus for training B**: concatenate all cleaned text into `corpus.txt`, and hold back 5 to 10 % as `corpus_val.txt`.
7. **Make Q&A pairs** for fine-tuning A and B:
   - Write 50 to 100 by hand from the PDFs (these are your best data and your test set).
   - Optionally generate more: give each chunk to a local LLM (through Ollama) with "write 3 questions this text answers, with answers quoted from it". Review a sample by hand; drop pairs not supported by the text.
   - Save as `qa_train.jsonl` and `qa_test.jsonl` in chat format (`{"messages": [{"role":"user",…},{"role":"assistant",…}]}`). **Never** train on the test file.
8. Check: count pages, chunks and pairs; open 10 random chunks and read them. Bad extraction here ruins everything after it.

## Phase 2. Retrieval (RAG): the part that makes answers correct

Fine-tuning teaches style and vocabulary; it doesn't reliably store facts. Retrieval does. Build this
before any training.

1. Pick an **embedding model** that runs on CPU (a small sentence-transformers model such as an `all-MiniLM` / `bge-small` / `e5-small` class model, or `nomic-embed-text` through Ollama).
2. Embed every chunk; store vectors and metadata in **Chroma** or **FAISS** (start with Chroma: it persists to disk and filters by metadata).
3. Write `retrieve(query, k=5)` → top-k chunks with file and page.
4. Optional improvements, one at a time and measured with `eval/`: hybrid search (BM25 + vectors), a re-ranker (cross-encoder), query rewriting.
5. Test retrieval alone with `qa_test.jsonl`: for each question, is the right page in the top 5? Aim for 80 %+ before moving on.

## Phase 3. Path A: download a model, use it, then fine-tune it

### 3a. Run a downloaded model (no training yet)

1. Install **Ollama** in the VM (or llama.cpp). Pull a small instruct model that fits CPU RAM: 1B to 4B parameters, 4-bit quantised (for example a Llama 3.2, Qwen, Gemma or Phi small instruct model; check the licence of the one you choose).
2. **Sample code is ready: [model_a/answer.py](model_a/answer.py)** (copy and run; tested). It works even before Phases 1 and 2: it reads `data/pdfs/` directly, finds passages with BM25, and asks Ollama.

   ```bash
   ollama pull llama3.2:3b && pip install pymupdf
   python3 model_a/answer.py "your question" --pdf-dir data/pdfs --show-context   # one question
   python3 model_a/answer.py --pdf-dir data/pdfs                                   # chat loop
   ```

   What it does (so you can extend it): build a prompt = system rule ("answer only from the context, cite file and page, say 'not in the documents' if missing") + retrieved chunks + question; call the model; return answer + sources.
3. Run `eval/` on `qa_test.jsonl` and save the score as **baseline A0**.

### 3b. Fine-tune it on your PDFs (LoRA)

1. Choose the **same model** in Hugging Face format (not the Ollama GGUF).
2. Use **PEFT LoRA** (or QLoRA) with the Hugging Face `transformers` + `trl` `SFTTrainer`. On CPU only a ~0.5B to 1B model is practical; for 1B to 4B use a free Colab/Kaggle GPU, or a tool such as Unsloth there.
3. Training data: `qa_train.jsonl`, and include the retrieved context in each training prompt so the model learns to **answer from context** (this is what makes it better at RAG, not worse).
4. Start small: LoRA rank 8 to 16, 1 to 3 epochs, learning rate around 1e-4 to 2e-4. Watch validation loss; stop when it rises.
5. Merge the LoRA adapter into the base model, convert to **GGUF** with llama.cpp's converter, quantise (Q4_K_M), and load it into Ollama with a `Modelfile`.
6. Run `eval/` again → **A1**. Keep the fine-tune only if A1 beats A0. If it doesn't, the data is the problem: fix Phase 1, not the hyper-parameters.

## Phase 4. Path B: build and train your own model

Follow your [07_Tiny_LLM_Agent](../07_Tiny_LLM_Agent/) and [04_LLM-Engineering-Path](../04_LLM-Engineering-Path/) work, now in PyTorch.

1. **Tokenizer**: train a byte-level BPE tokenizer on `corpus.txt` with the Hugging Face `tokenizers` library (vocabulary 4k to 8k for a small corpus). Save it.
2. **Model**: write a decoder-only transformer: token + position embeddings, N blocks of (causal self-attention + MLP + LayerNorm + residual), final linear to the vocabulary. Start tiny: 4 to 6 layers, 4 to 8 heads, width 256 to 384, context 256 to 512 (a few million parameters, trainable on CPU).
3. **Pre-train** with next-token prediction on `corpus.txt`: AdamW, warm-up + cosine learning rate, gradient clipping, checkpoint every N steps. Track training and `corpus_val.txt` loss.
4. **Expect overfitting**: a few PDFs are maybe tens of thousands to a few million tokens. Ways to help: dropout, stop early, or first pre-train on a public small corpus (for example TinyStories or a Wikipedia subset) and then continue on your PDFs.
5. **Fine-tune** the same model on `qa_train.jsonl` with a simple chat template (`<user> … <assistant> …`), computing loss only on the assistant tokens.
6. **Generate** with temperature and top-k sampling; write `model_b/answer.py` with the same interface as model A (`answer(question, context) → text`).
7. Optional: load model B into the RAG pipeline (context + question) and compare with A on `eval/`. Write down what you learn; for a PhD this comparison is the interesting result.

## Phase 5. Path C: MCP server and client

1. Install the official **MCP Python SDK** (`mcp` on PyPI). Its v1 and v2 APIs differ, so pin one version and follow that version's docs.
2. In `mcp_server/server.py`, create a **FastMCP** server with these tools:

   | Tool | Input | Output |
   |---|---|---|
   | `search_pdfs` | `query`, `k` | chunks with file, page, score |
   | `ask_model_a` | `question` | answer + sources (RAG + model A) |
   | `ask_model_b` | `question` | answer from your own model |
   | `list_documents` | none | the indexed PDFs with page counts |

   Optionally expose each PDF as an MCP **resource** (`pdf://{name}/{page}`) and a "cite your sources" **prompt**.
3. Run it over **stdio** first for local testing, then over **Streamable HTTP** (bind to `127.0.0.1`) so the chatbot and other hosts can reach it.
4. Test with the **MCP Inspector** (`mcp dev server.py`): call every tool by hand.
5. Add it to **Claude Desktop** or VS Code as an MCP server; ask a question about your PDFs and check the tool call happens.
6. In `chatbot/mcp_client.py`, connect with the SDK's client session, `list_tools()`, then `call_tool()`. Convert MCP tool schemas into your local model's tool/function-calling format (Ollama supports tools for models that do).

## Phase 6. The chatbot and the router

1. **Router** (`chatbot/router.py`), simplest first:
   - Rules: `/a …` → model A, `/b …` → model B, `/search …` → `search_pdfs` only, everything else → model A with RAG.
   - Then make it smart: ask model A to pick a tool (tool calling over the MCP tool list), or train a tiny classifier on example queries.
   - Fallback: if retrieval scores are all low, answer "not found in your documents" instead of guessing.
2. **Conversation memory**: keep the last N turns; rewrite follow-up questions ("what about page 5?") into standalone queries before retrieval.
3. **UI**: Gradio `ChatInterface` or Streamlit chat, with a model selector (A / B / auto), a sources panel (file + page, click to open), and streaming output.
4. **API**: wrap the router in FastAPI (`POST /chat`) so the UI, a CLI and other tools share one backend.
5. **Run it all** with one command (Makefile target or `docker compose`: Ollama, MCP server, chatbot).

## Phase 7. Evaluate (do this after every change)

1. `eval/run.py`: for each pair in `qa_test.jsonl`, record retrieval hit@5, answer correctness (exact facts present, or an LLM-as-judge with a fixed rubric), citation correctness (right file/page), and latency.
2. Keep a results table: A0 (download + RAG), A1 (+ LoRA), B (own model), B + RAG, and the router in auto mode.
3. Add 20 questions whose answers are **not** in the PDFs: the bot must say so (hallucination check).

## Phase 8. Security (your research area, so test it)

| Risk | What to do |
|---|---|
| Prompt injection hidden in a PDF ("ignore previous instructions…") | Treat retrieved text as data: delimit it, tell the model so, and add an injected test PDF to `eval/` |
| MCP tool misuse | Expose read-only tools only; validate inputs; no shell or file-write tools; bind HTTP to localhost; add auth before exposing beyond the VM |
| Data leakage | Private PDFs stay out of git and out of public model uploads; a fine-tuned model can memorise text, so don't publish weights trained on confidential PDFs |
| Supply chain | Download models only from official pages; prefer `safetensors`/GGUF over pickle files; record model hashes |
| Licences | Check the model licence (some restrict use or require attribution) and the PDFs' copyright before training |

## Phase 9. Write it up

1. `README.md` in this folder: architecture diagram, how to run each phase, results table.
2. `docs/decisions.md`: why this chunk size, embedding, base model and LoRA settings, with the eval numbers that justified them.
3. Link the project from [11_AI-Agents/README.md](../README.md) and add it to `mkdocs.yml`.

## Suggested order and milestones

| # | Milestone | Done when |
|---|---|---|
| 1 | Phases 0 to 2 | `retrieve()` finds the right page for 80 %+ of test questions |
| 2 | Phase 3a + 6 (rules router) + 7 | chatbot answers with citations; baseline A0 recorded |
| 3 | Phase 5 | Claude Desktop (or VS Code) answers through your MCP server |
| 4 | Phase 3b | A1 recorded and compared with A0 |
| 5 | Phase 4 | your own GPT trains, generates, and is scored as B |
| 6 | Phase 6 (smart router) + 8 | auto-routing works; injection tests pass |

## Next lesson

[Lesson 2: from the PDF chatbot to agents and a multi-agent system](../03_PDF-Agents-To-MAS-SecondLesson/README.md)

## References

- MCP Python SDK: https://github.com/modelcontextprotocol/python-sdk and docs at https://py.sdk.modelcontextprotocol.io/
- MCP specification: https://modelcontextprotocol.io/
- Ollama (local models, Modelfile, tool calling): https://ollama.com/ and https://github.com/ollama/ollama
- llama.cpp (GGUF conversion and quantisation): https://github.com/ggml-org/llama.cpp
- Hugging Face Transformers, PEFT, TRL: https://huggingface.co/docs
- PyMuPDF: https://pymupdf.readthedocs.io/
- Chroma: https://docs.trychroma.com/ · FAISS: https://github.com/facebookresearch/faiss
- nanoGPT (reference for Path B): https://github.com/karpathy/nanoGPT
- Gradio: https://www.gradio.app/ · FastAPI: https://fastapi.tiangolo.com/
