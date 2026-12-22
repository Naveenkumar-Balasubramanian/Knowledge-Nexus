# 01 AI concepts and design: from Gen AI to agents, explained with diagrams

> [!WARNING]
> **Heads-up: how this content was made.** This page was written **with the help of Claude** (Anthropic's AI assistant). Facts that change (who governs MCP, how terms such as "agent harness" are used) were checked in December 2026 against the Linux Foundation, Anthropic engineering posts and vendor documentation. Everything else is general, stable AI knowledge. Product names are examples.

[← 50 AI architecture](README.md) · Hands-on: [02 basic model](../02_BasicAIModel/README.md) · [03 neural network](../03_AI-Basics-Neural-Networks/README.md) · [04 LLM](../04_Build-LLM-From-Scratch/README.md) · [05 agent](../05_Build-Agent-From-Scratch/README.md) · [06 MAS](../06_Build-MAS-From-Scratch/README.md)

**How to read this page:** every concept gets the same four parts:
1. **What it is**, in one or two sentences.
2. **How it's designed**, as a diagram.
3. **Key terms.**
4. **Where to try it** in this repo.

The sections build on each other, from the outermost idea (AI) to the newest (agents working together).

| # | Concept | One line |
|---|---|---|
| 0 | [The big picture](#0-the-big-picture) | How all the pieces fit together |
| 1 | [AI, ML, deep learning, Gen AI](#1-ai-ml-deep-learning-gen-ai) | Each one is a subset of the one before |
| 2 | [Generative AI](#2-generative-ai) | Models that create new content |
| 3 | [LLM: inside the model](#3-llm-inside-the-model) | A next-token predictor built from transformer blocks |
| 4 | [How an LLM is made](#4-how-an-llm-is-made) | Pre-training, then instruction tuning, then preference tuning |
| 5 | [Prompt and context engineering](#5-prompt-and-context-engineering) | Choosing what goes into the context window |
| 6 | [RAG](#6-rag-retrieval-augmented-generation) | Look the facts up, then answer |
| 7 | [Tool use and MCP](#7-tool-use-and-mcp) | The model asks; code acts |
| 8 | [Agent harness](#8-agent-harness) | Everything around the model that turns it into an agent |
| 9 | [Agents and workflows](#9-agents-and-workflows) | Fixed paths versus self-directed loops |
| 10 | [Multi-agent systems and protocols](#10-multi-agent-systems-and-protocols) | Agents talking to tools (MCP) and to each other (A2A) |
| 11 | [Evals, guardrails, observability](#11-evals-guardrails-observability) | How you know it works, and keep it safe |
| 12 | [Glossary](#12-glossary) | 40 terms in one table |

## 0. The big picture

```mermaid
flowchart LR
    subgraph M["Model (the brain)"]
        LLM["LLM<br/>next-token predictor"]
    end
    subgraph H["Harness (everything that is not the model)"]
        LOOP["Agent loop"]
        CTX["Context management"]
        TOOLS["Tools (MCP)"]
        MEM["Memory"]
        RAG["Retrieval (RAG)"]
        PERM["Permissions, hooks,<br/>sandbox"]
        OBS["Tracing, evals"]
    end
    U(["User or event"]) --> LOOP
    LOOP <--> LLM
    LOOP <--> CTX & TOOLS & MEM & RAG
    PERM -.guards.-> TOOLS
    OBS -.watches.-> LOOP
    TOOLS --> W[("Files, APIs,<br/>devices, vehicles")]
    LOOP <-->|"A2A / message bus"| OTHER["Other agents"]
```

The idea behind this page, in three equations:
- **LLM + harness = agent.**
- **Agents + a protocol + trust rules = multi-agent system.**
- **Model quality** sets what is possible; the **harness design** sets what is safe and useful.

## 1. AI, ML, deep learning, Gen AI

**What it is:** each term is a subset of the one before.

```mermaid
flowchart TB
    subgraph AI["Artificial intelligence: any system that performs tasks needing 'intelligence'"]
        RULES["Rules and search<br/>expert systems, path planning"]
        subgraph ML["Machine learning: learns patterns from data"]
            CLASSIC["Classic ML<br/>decision trees, SVM, regression"]
            subgraph DL["Deep learning: many-layer neural networks"]
                DISC["Discriminative DL<br/>classify, detect, predict<br/>CNN for images, IDS for CAN"]
                subgraph GEN["Generative AI: creates new content"]
                    LLM2["LLMs (text, code)"]
                    DIFF["Diffusion (images, video)"]
                    AUD["Speech and audio models"]
                end
            end
        end
    end
```

| Level | Learns from data? | Output | Automotive example | Try it here |
|---|---|---|---|---|
| AI (rules) | No: a human writes the logic | Decisions | `if rpm > 6500: warn` | – |
| Machine learning | Yes | Labels, numbers | Predicting battery state of health | [03 my-ai-project](../03_AI-Basics-Neural-Networks/my-ai-project/README.md) |
| Deep learning | Yes, with many layers | Labels, numbers, embeddings | Pedestrian detection, CAN intrusion detection | [03 nn_from_scratch](../03_AI-Basics-Neural-Networks/README.md), [12](../13_Backprop_Detection_MAS/README.md) |
| Generative AI | Yes, at large scale | **New** text, images, code, audio | Voice assistant, writing test cases | [04 LLM](../04_Build-LLM-From-Scratch/README.md) |

**Discriminative vs generative:** a discriminative model answers "which class is this?" A generative model learns what the data looks like well enough to produce **new** samples of it.

## 2. Generative AI

**What it is:** models that learn the shape of their training data and sample new data from it. Different kinds of content use different designs:

| Family | How it generates | Used for | Examples |
|---|---|---|---|
| **Autoregressive transformer** | One token at a time, each based on all previous tokens | Text, code, also images and speech as tokens | Claude, GPT, Llama, Qwen, your [03](../04_Build-LLM-From-Scratch/README.md) |
| **Diffusion** | Starts from noise and removes it step by step, guided by a prompt | Images, video, audio | Stable Diffusion, image and video generators |
| **VAE / GAN** (older) | A decoder from a hidden code (VAE); a generator against a critic (GAN) | Images, synthetic data | Earlier face generators, data augmentation |
| **Multimodal** | Several inputs and outputs, all mapped into one token or embedding space | Image + text questions, speech in and out | Vision-language models, voice assistants |

```mermaid
flowchart LR
    subgraph AR["Autoregressive (LLM)"]
        direction LR
        P["prompt tokens"] --> N1["predict token 1"] --> N2["append, predict token 2"] --> N3["... until stop"]
    end
    subgraph DF["Diffusion (images)"]
        direction LR
        Z["pure noise"] --> D1["denoise step 1"] --> D2["step 2"] --> D3["... step N = image"]
        T["text prompt"] -.guides.-> D1 & D2 & D3
    end
```

## 3. LLM: inside the model

**What it is:** a **large language model** is a transformer neural network trained to predict the **next token**. To see that idea in about 200 lines of plain Python, run [02 Basic AI model](../02_BasicAIModel/README.md). Everything else it seems to do (answering, coding, reasoning) emerges from doing that very well, at huge scale.

```mermaid
flowchart LR
    TXT["'The boot ROM'"] --> TOK["Tokenizer<br/>text to ids<br/>[464, 6297, 13224]"]
    TOK --> EMB["Embedding<br/>each id to a vector<br/>+ position"]
    EMB --> B1["Transformer block 1<br/>attention + MLP"]
    B1 --> B2["block 2"] --> BN["... block N"]
    BN --> HEAD["Output layer<br/>one score per vocabulary token"]
    HEAD --> SM["Softmax<br/>probabilities"]
    SM --> SAMP["Sampling<br/>temperature, top-k, top-p"]
    SAMP --> NEXT["' checks'"]
    NEXT -.append and repeat.-> TOK
    KV[("KV cache<br/>keeps earlier attention results,<br/>so each new token is cheap")] -.-> B1 & B2 & BN
```

| Term | Meaning | Typical size today | In your [03](../04_Build-LLM-From-Scratch/README.md) |
|---|---|---|---|
| Token | A piece of text (part of a word) | about 3–4 English characters | about 1.7 characters (small vocabulary) |
| Vocabulary | All tokens the model knows | 32k–256k | 512 |
| Parameters | The learned numbers (weights) | 1 billion – 1 trillion+ | 0.88 million |
| Context window | How many tokens the model can see at once | 128k – 1M+ | 128 |
| Attention | Each token weighs every earlier token | – | `step3_attention_by_hand.py` |
| Temperature | How random the sampling is | 0 (exact) – 1 (creative) | `--temperature` |
| **Mixture of experts (MoE)** | Many expert MLPs, of which only a few run for each token | Hundreds of experts, a few % active | – (see [Magnitude](../AI-Trends.md)) |
| **Quantization** | Store the weights with fewer bits (16 → 8 → 4) | 4-bit for laptops and phones | – |
| **Small language model (SLM)** | 1–10 B parameters; runs on-device | Phones, cars, Dragon Q6A | [12 Tiny LLM](../12_Tiny_LLM_Agent/README.md) |
| **Reasoning model** | Trained to write out intermediate steps ("thinking") before the answer; spends more compute at answer time | – | – |
| **Hallucination** | A fluent but wrong answer: the model predicts *likely* text, not *true* text | – | Your 04 invents "codertificate" |

## 4. How an LLM is made

**What it is:** three training stages turn random weights into a helpful assistant. After that, optional steps adapt it, and deployment makes it run.

```mermaid
flowchart LR
    D[("Trillions of tokens<br/>web, books, code")] --> PT["1 Pre-training<br/>predict the next token"]
    PT --> BASE["Base model<br/>continues text, doesn't follow orders"]
    BASE --> SFT["2 Supervised fine-tuning (SFT)<br/>example conversations"]
    SFT --> INST["Instruction model<br/>follows requests"]
    INST --> PREF["3 Preference tuning<br/>RLHF / RLAIF / DPO:<br/>learn which answer is better"]
    PREF --> CHAT["Assistant model<br/>helpful, harmless, honest"]
    CHAT --> RL["(optional) RL on verifiable tasks<br/>maths, code: reasoning models"]
    CHAT --> EVAL["Evaluate + red-team"]
    RL --> EVAL
    EVAL --> DEP["Deploy: API, local, edge"]
    CHAT -.your data.-> LORA["Fine-tune with LoRA<br/>small add-on weights"]
    CHAT -.smaller copy.-> DIST["Distillation<br/>a small model learns from a big one"]
    DIST --> Q["Quantise, then run on device"]
```

| Stage | Data | Cost | Who does it | Try it |
|---|---|---|---|---|
| Pre-training | Huge unlabelled text | Very high (thousands of GPUs, for weeks) | AI labs | [03](../04_Build-LLM-From-Scratch/README.md), the same idea at toy scale |
| SFT | Thousands to millions of example dialogues | Medium | Labs, also companies | [09 step 7](../09_LLM-Engineering-Path/README.md) |
| Preference tuning (RLHF, DPO) | Pairs of "better / worse" answers | Medium | Labs | [09 step 9](../09_LLM-Engineering-Path/README.md) |
| LoRA fine-tuning | Hundreds to thousands of your examples | Low (one GPU, or a CPU for tiny models) | You | [09 step 8](../09_LLM-Engineering-Path/README.md) |
| Distillation + quantization | Outputs of the big model | Low–medium | Labs, chip vendors | – |

## 5. Prompt and context engineering

**What it is:**
- **Prompt engineering:** writing good instructions.
- **Context engineering:** deciding **everything** that goes into the context window for each model call. That includes the instructions, the tool descriptions, memory, retrieved documents and earlier steps. The model only "knows" what is in this window, plus its training.

```mermaid
flowchart TB
    subgraph CW["One model call: the context window (limited size, for example 200k tokens)"]
        direction TB
        S1["System prompt: role, rules, output format"]
        S2["Project rules files: AGENTS.md / CLAUDE.md"]
        S3["Tool descriptions (JSON schemas, MCP)"]
        S4["Memory: facts from earlier sessions"]
        S5["Retrieved documents (RAG)"]
        S6["Conversation so far + tool results<br/>(compacted when it gets long)"]
        S7["The user's latest message"]
    end
    CW --> OUT["Model output:<br/>an answer or a tool call"]
```

| Technique | What it does |
|---|---|
| System prompt | Sets the role, rules and format once for the whole session |
| Few-shot examples | Shows 2–5 input → output pairs, so the model copies the pattern |
| Structured output | Asks for JSON matching a schema, so code can read the reply ([04](../05_Build-Agent-From-Scratch/README.md) uses this) |
| Step-by-step / reasoning | Lets the model work through intermediate steps before the answer |
| **Compaction** | When the window fills up, the harness summarises older turns and keeps the recent ones |
| **Just-in-time retrieval** | Keeps only references (file names, IDs) in the context, and loads the content when it's needed |

**Design rule:** more context isn't always better. Irrelevant text costs money and can distract the model. Choose what goes in.

## 6. RAG (retrieval-augmented generation)

**What it is:** before answering, **search** your documents and put the best passages into the prompt. The model then answers from them, and can cite them.

```mermaid
flowchart LR
    subgraph IDX["Indexing (once, offline)"]
        direction TB
        DOCS[("PDFs, manuals,<br/>standards, notes")] --> CH["Split into chunks<br/>(about 300–800 tokens)"]
        CH --> EM["Embedding model<br/>chunk to vector"]
        EM --> VDB[("Vector database")]
    end
    subgraph QRY["Answering (each question)"]
        direction TB
        Q(["Question"]) --> QE["Embed the question"]
        QE --> SR["Search: nearest chunks<br/>(+ keyword search)"]
        SR --> RR["Re-rank, keep the top 3–5"]
        RR --> PR["Prompt = question + chunks"]
        PR --> L["LLM"]
        L --> A(["Answer with sources"])
    end
    VDB --> SR
```

**Where it goes wrong:**
- Bad chunking (the answer is split across two chunks).
- The wrong chunks are found.
- The model ignores the chunks.
- A poisoned document is retrieved: an indirect prompt injection.

**Try it:** [07 PDF chatbot](../07_PDF-Chatbot-Own-Model-FirstLesson/README.md), [09 step 13](../09_LLM-Engineering-Path/README.md), and the keyword version in [05 `search_notes`](../05_Build-Agent-From-Scratch/tools.py).

## 7. Tool use and MCP

**What it is:** the model **can't act**. It can only *ask* for an action, as a structured tool call. **Code** (the harness) decides whether to run it, runs it, and returns the result. **MCP** (Model Context Protocol) is the standard plug that lets any AI app use any tool server.

```mermaid
sequenceDiagram
    participant U as User
    participant H as Harness / MCP client
    participant M as LLM
    participant S as MCP server (tool)
    H->>S: list tools (names, descriptions, JSON schemas)
    U->>H: "What does fault code P0301 mean?"
    H->>M: context + tool list + question
    M-->>H: tool call: lookup_dtc({"code": "P0301"})
    H->>H: check: allowed? valid arguments? approval needed?
    H->>S: call lookup_dtc
    S-->>H: result (data)
    H->>M: tool result, marked as data
    M-->>H: final answer
    H-->>U: "Misfire on cylinder 1 ..."
```

| MCP part | Role | In the repo |
|---|---|---|
| **Host** | The AI app (Claude Desktop, VS Code, Claude Code, your agent) | [15 `agent.py`](../15_MCP-Demo/README.md) |
| **Client** | One connection from the host to one server | [15 `client.py`](../15_MCP-Demo/README.md) |
| **Server** | Offers **tools** (actions), **resources** (read-only data) and **prompts** (templates) | [15 `server.py`](../15_MCP-Demo/README.md) |
| Transport | stdio (local child process) or HTTP (remote, needs auth) | stdio |

Since December 2025, MCP has been governed by the **Agentic AI Foundation (AAIF)** under the Linux Foundation, together with OpenAI's **AGENTS.md** (a rules file for coding agents) and Block's **goose** ([Linux Foundation](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation)).

## 8. Agent harness

**What it is:** the **harness** is **all the software around the model**: the loop, tools, context management, memory, permissions, sandbox, sub-agents, session state and logging. A common rule of thumb: *if it isn't the model, it's the harness*. The model is the engine; the harness is the rest of the car.

Examples of harnesses: Claude Code, OpenAI Codex, Cursor, goose. **SDKs** let you build your own on the same core, for example the Claude Agent SDK, which Anthropic describes as a general-purpose agent harness ([Anthropic engineering](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)). Your [05 project](../05_Build-Agent-From-Scratch/README.md) is a **mini harness** written from scratch.

```mermaid
flowchart TB
    subgraph HARN["Agent harness"]
        direction TB
        LOOP["1 Agent loop<br/>call model, then run tool, then feed back,<br/>until done or step limit"]
        CTX["2 Context management<br/>build the prompt, compaction,<br/>token budget"]
        REG["3 Tools and skills registry<br/>built-in tools, MCP servers,<br/>skills / instruction files"]
        PERM["4 Permissions and hooks<br/>allow/deny rules, human approval,<br/>pre/post-tool checks"]
        SBX["5 Sandbox<br/>container, VM, or limited folders<br/>for code and shell"]
        MEM["6 Memory and state<br/>files, notes, session resume"]
        SUB["7 Sub-agents<br/>delegate a task with a fresh context"]
        OBS["8 Observability<br/>trace of every step, cost, errors"]
    end
    MODEL["LLM"] <--> LOOP
    LOOP --> CTX & REG
    REG --> PERM --> SBX
    LOOP <--> MEM
    LOOP --> SUB
    OBS -.-> LOOP & REG
    RULES[["AGENTS.md / CLAUDE.md<br/>project rules, reloaded every session"]] --> CTX
```

| Harness component | Why it exists (the model's limit it fixes) | In your [04](../05_Build-Agent-From-Scratch/README.md) |
|---|---|---|
| Agent loop | One model call can't finish multi-step work | `Agent.run()` |
| Context management | The window is limited and the model forgets between calls | `system_prompt()`, `max_obs_chars` |
| Tools registry | The model can't act on the world | `@tool`, `REGISTRY` |
| Permissions and hooks | The model can be tricked or wrong | `validate()`, `confirm=`, allowlist |
| Sandbox | Running code or a shell is dangerous | Not built: exercise (Docker / VM) |
| Memory and state | Nothing survives between sessions | `LongTermMemory` |
| Sub-agents | A long task fills one context window | Not built: see [05](../06_Build-MAS-From-Scratch/README.md) |
| Observability | You need to know what it did | `trace.jsonl` |

**Design rule:** as models get better, good harnesses get **thinner**, not thicker. Keep the rules that are about **safety** (permissions, sandbox, approval) in code, and leave the **thinking** to the model.

## 9. Agents and workflows

**What it is:** both use LLMs and tools. The difference is **who decides the next step**:
- **Workflow:** your code decides the path (predictable, easy to test).
- **Agent:** the model decides the path in a loop (flexible, harder to predict).

Start with the simplest one that works.

```mermaid
flowchart TB
    subgraph WF["Workflows: code decides the path"]
        direction LR
        C1["Prompt chaining<br/>A, then B, then C"]
        C2["Routing<br/>classify, then the right handler"]
        C3["Parallelisation<br/>several calls at once, then merge or vote"]
        C4["Orchestrator-workers<br/>split the task, then workers, then combine"]
        C5["Evaluator-optimiser<br/>draft, critique, improve, repeat"]
    end
    subgraph AGT["Agent: the model decides the path"]
        direction LR
        G1(["Goal"]) --> G2["Think"] --> G3["Act (tool)"] --> G4["Observe"] --> G2
        G2 --> G5(["Done"])
    end
    WF -->|"more autonomy,<br/>more risk"| AGT
```

| Autonomy level | Who acts | Example | Controls you need |
|---|---|---|---|
| 0 Assistant | The human does everything; the AI only suggests | Chat answers | Output review |
| 1 Workflow | Code runs fixed LLM steps | Summarise, then classify, then file a ticket | Tests per step |
| 2 Agent with approval | The agent proposes; a human approves each action | [04](../05_Build-Agent-From-Scratch/README.md) `save_note` | Approval prompt that shows the raw action |
| 3 Agent within limits | The agent acts alone within an allowlist and a sandbox | Coding agent in a container | Sandbox, allowlist, step and cost limits, trace |
| 4 Multi-agent | Agents assign work to and check each other | [05](../06_Build-MAS-From-Scratch/README.md) | Agent identity, signed messages, independent verification |

These five workflow patterns are the ones Anthropic described in *Building effective agents* (December 2024).

## 10. Multi-agent systems and protocols

**What it is:** several agents with **roles** that send each other messages. Use it when the work needs distinct skills, parallel work or **independent checking**. Two open protocols divide the job:
- **MCP:** an agent talks to **tools and data**.
- **A2A (Agent2Agent):** an agent talks to **another agent**: discovery through "agent cards", tasks, and results.

Google gave A2A to the Linux Foundation in 2025, and the AAIF now lists it next to MCP and AGENTS.md ([aaif.io](https://aaif.io)).

```mermaid
flowchart LR
    subgraph ORG1["Your system"]
        SUP["Supervisor agent"]
        AN["Analyst agent"]
        RV["Reviewer agent"]
        SUP <-->|"internal bus<br/>(signed messages)"| AN & RV
    end
    subgraph ORG2["Partner system"]
        EXT["Supplier's agent"]
    end
    SUP <-->|"A2A: agent card,<br/>task, result"| EXT
    AN -->|MCP| T1[("CAN log tool")]
    RV -->|MCP| T2[("Fault code DB")]
    EXT -->|MCP| T3[("Supplier parts API")]
```

| Organisation pattern | Strength | Weakness | Try it |
|---|---|---|---|
| Pipeline | Simple | One bad link breaks it | [06 `pipeline`](../06_Build-MAS-From-Scratch/README.md) |
| Supervisor | Reassigns failed work | A single point of trust | [06 `supervisor`](../06_Build-MAS-From-Scratch/README.md) |
| Vote / debate | Survives one bad agent | 3× the cost | [06 `vote`](../06_Build-MAS-From-Scratch/README.md) |
| Decentralised consensus | No central point | Needs Byzantine-resilient rules | [13](../14_MAS-Consensus-Attack-Lab/README.md) |

## 11. Evals, guardrails, observability

**What it is:**
- **Evals** measure whether the system does the job: test sets, graded by code, humans or another model.
- **Guardrails** limit what it may do.
- **Observability** records what it did.

Together they form a loop.

```mermaid
flowchart LR
    BUILD["Build / change<br/>prompt, tools, model"] --> EVAL["Evals<br/>test set, pass rate,<br/>red-team attacks"]
    EVAL -->|"good enough"| DEPLOY["Deploy<br/>with guardrails"]
    EVAL -->|"not yet"| BUILD
    DEPLOY --> OBS["Observe<br/>traces, costs, failures,<br/>user feedback"]
    OBS -->|"new failure cases<br/>become test cases"| EVAL
```

| Part | Examples | In the repo |
|---|---|---|
| Evals | Fixed question set with expected answers; LLM-as-judge; security test cases | `tests/` in 04, 05, 06, 15; [EXPERIMENTS.md](../04_Build-LLM-From-Scratch/EXPERIMENTS.md) |
| Guardrails | Input/output filters, allowlists, approval, step and cost limits | [04](../05_Build-Agent-From-Scratch/README.md) |
| Observability | Traces (one per step), cost per task, error rate | `trace.jsonl`, [06 transcript](../06_Build-MAS-From-Scratch/README.md) |
| Security | Threats and controls per layer | [50 README §4: Security in AI](README.md#4-security-in-ai) |

## 12. Glossary

| Term | Meaning |
|---|---|
| A2A (Agent2Agent) | Open protocol for agents talking to other agents |
| Agent | An LLM in a loop that chooses actions (tool calls) to reach a goal |
| AGENTS.md / CLAUDE.md | A Markdown file in a repo with rules for coding agents, loaded every session |
| Attention | How a transformer lets each token use information from other tokens |
| Base model | Model after pre-training only; continues text but doesn't follow instructions |
| Chunk | A piece of a document stored for retrieval |
| Compaction | Summarising old conversation turns to free up context space |
| Context engineering | Choosing everything that goes into each model call |
| Context window | The maximum number of tokens the model sees at once |
| Diffusion model | A generator that turns noise into an image step by step |
| Distillation | Training a small model to copy a big model's outputs |
| DPO / RLHF / RLAIF | Ways to tune a model on "better vs worse" answers (from humans or from AI feedback) |
| Embedding | A vector that represents meaning; similar texts get nearby vectors |
| Eval | A test that measures how well the AI system does its job |
| Few-shot | Putting a few examples in the prompt |
| Fine-tuning | Training an existing model further on your own examples |
| Foundation model | A large model pre-trained on broad data, adapted to many tasks |
| Function / tool calling | The model returns a structured request to run a named tool with arguments |
| Gen AI | AI that creates new content: text, images, code, audio |
| Guardrail | A check or limit around the model: filters, allowlists, approval |
| Hallucination | A fluent but false output |
| Harness | All the software around the model: loop, tools, context, memory, permissions, sandbox |
| Inference | Running a trained model to get outputs |
| KV cache | Stored attention keys and values, so generation doesn't redo earlier tokens |
| LLM | Large language model: a transformer trained to predict the next token |
| LoRA / QLoRA | Fine-tuning by training small add-on matrices; QLoRA does it on a 4-bit model |
| MCP | Model Context Protocol: the standard for connecting AI apps to tools and data |
| Memory (agent) | Information kept beyond one model call: the session, or long-term notes |
| MoE | Mixture of experts: only a few expert sub-networks run per token |
| Multi-agent system (MAS) | Several agents with roles that coordinate by messages |
| Multimodal | Handles more than one type of input or output (text, image, audio) |
| Parameters / weights | The learned numbers inside a model |
| Pre-training | The first, largest training stage: next-token prediction on huge text |
| Prompt injection | Text that tricks the model into ignoring its instructions (direct, or hidden in data) |
| Quantization | Storing the weights in fewer bits, to save memory and run faster |
| RAG | Retrieval-augmented generation: search first, then answer from the results |
| Reasoning model | A model trained to work through intermediate steps before answering |
| SFT | Supervised fine-tuning on example conversations |
| Skill | A packaged instruction file (plus scripts) that a harness loads when a task needs it |
| SLM | Small language model (about 1–10 B parameters), suited to on-device use |
| Sub-agent | An agent that another agent starts for a sub-task, with its own fresh context |
| Temperature | A sampling setting: low = predictable, high = varied |
| Token | The unit of text a model reads and writes |
| Transformer | The neural network design behind LLMs: attention + MLP blocks |
| Vector database | A store that finds the embeddings nearest to a query |
| Workflow (LLM) | LLM calls in a fixed path that code decides |

## Sources

| Source | Used for |
|---|---|
| [Linux Foundation: Agentic AI Foundation formed (9 Dec 2025)](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation) | MCP, AGENTS.md and goose under the AAIF |
| [Agentic AI Foundation](https://aaif.io) | A2A listed among the AAIF projects |
| [Anthropic engineering: Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Claude Agent SDK as a general-purpose agent harness; compaction |
| [Anthropic: Building effective agents (Dec 2024)](https://www.anthropic.com/engineering/building-effective-agents) | The five workflow patterns, workflows vs agents |
| [MCP specification](https://modelcontextprotocol.io) | Hosts, clients, servers; tools, resources, prompts |
