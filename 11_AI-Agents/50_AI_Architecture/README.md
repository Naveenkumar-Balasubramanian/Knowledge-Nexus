# 50 AI architecture: building blocks, use cases, alternatives and security

> [!WARNING]
> **Heads-up: how this content was made.** This page was written **with the help of Claude** (Anthropic's AI assistant) from public sources: OWASP, NIST, MITRE, EU law-firm summaries of the AI Act, and vendor documentation. Facts that change over time (regulation dates, risk lists) were checked in December 2026. Product names are examples, not recommendations; check the linked sources before you rely on them.

[← AI agents](../README.md) · Hands-on: [02 basic model](../02_BasicAIModel/README.md) · [04 Build an LLM](../04_Build-LLM-From-Scratch/README.md) · [05 Build an agent](../05_Build-Agent-From-Scratch/README.md) · [06 Build a MAS](../06_Build-MAS-From-Scratch/README.md)

**Pages in this folder:**

| Page | What it covers |
|---|---|
| **This page** | The layers of an AI system, use cases, alternatives, the Security in AI diagram, frameworks |
| [01 Concepts and design](01_Concepts-and-Design.md) | Gen AI, LLM, training, context engineering, RAG, tools and MCP, **agent harness**, agents vs workflows, MAS and A2A, evals, a 40-term glossary: each with a design diagram |
| [02 Attacks and what to check](02_Attacks-and-Checklist.md) | **41 attacks** in 7 groups, each with how it works, what to check, the defence, its OWASP ID and a lab; plus a **44-item security review checklist** |

**What this page answers:**
1. What is an AI system made of, layer by layer?
2. Which architecture fits which use case?
3. What are the alternatives, and when do you pick each one?
4. Where are AI systems attacked, and what defends each layer? See the [security diagram](#4-security-in-ai).

## 1. The layers of an AI system

An "AI system" is much more than the model. In most real products, the model is one box among eight.

```mermaid
flowchart TB
    U(["Users, apps, devices, other agents"])
    subgraph APP["1 Interface"]
        UI["Chat UI, API, voice,<br/>IDE plug-in, in-vehicle HMI"]
    end
    subgraph ORCH["2 Orchestration"]
        AG["Agent loop / workflow /<br/>multi-agent team"]
        GR["Guardrails: input and output checks,<br/>allowlists, human approval"]
    end
    subgraph KNOW["3 Knowledge and tools"]
        RAG["Retrieval (RAG): documents,<br/>embeddings, vector database"]
        MEM["Memory: conversation,<br/>long-term facts"]
        TOOLS["Tools and APIs via MCP:<br/>search, code, databases, actuators"]
    end
    subgraph MODEL["4 Models"]
        FM["Foundation LLM<br/>(cloud API or open weights)"]
        FT["Fine-tuned / small models"]
        ML["Classic ML: classifiers,<br/>anomaly detectors, vision CNNs"]
    end
    subgraph SERVE["5 Serving and hardware"]
        INF["Inference server, quantization,<br/>batching, caching"]
        HW["GPU, CPU, NPU (e.g. Qualcomm<br/>Hexagon on QCS6490), cloud"]
    end
    subgraph DATA["6 Data and training"]
        DS["Data collection, cleaning,<br/>labelling, provenance"]
        TR["Pre-training, fine-tuning,<br/>evaluation"]
    end
    subgraph OPS["7 Operations"]
        MON["Logging, tracing, evaluation,<br/>cost and drift monitoring"]
    end
    subgraph GOV["8 Governance"]
        POL["Risk assessment, policies,<br/>AI Act, ISO/IEC 42001"]
    end
    U --> UI --> AG
    AG <--> GR
    AG <--> RAG & MEM & TOOLS
    AG <--> FM & FT & ML
    FM & FT & ML --> INF --> HW
    DS --> TR --> FT & ML
    MON -.-> AG & INF & RAG
    POL -.-> DATA & ORCH & MODEL
```

| Layer | What it does | Examples | Built from scratch in this repo |
|---|---|---|---|
| 1 Interface | How people and systems reach the AI | Web chat, REST API, VS Code extension, car HMI | [15 MCP demo](../15_MCP-Demo/README.md) client |
| 2 Orchestration | Decides the steps: call the model, call tools, loop, hand over between agents | Plain code, LangGraph, CrewAI, AutoGen/AG2, Semantic Kernel, OpenAI Agents SDK, Claude Agent SDK | [05 agent loop](../05_Build-Agent-From-Scratch/README.md), [06 MAS patterns](../06_Build-MAS-From-Scratch/README.md) |
| 3 Knowledge and tools | Gives the model facts it wasn't trained on, and hands to act with | pgvector, Chroma, Qdrant, FAISS; MCP servers | [07 PDF chatbot (RAG)](../07_PDF-Chatbot-Own-Model-FirstLesson/README.md), [15 MCP demo](../15_MCP-Demo/README.md) |
| 4 Models | Turn input into predictions or text | Claude, GPT, Gemini (cloud); Llama, Qwen, Mistral, Gemma (open weights); scikit-learn, small CNNs | [04 Build an LLM](../04_Build-LLM-From-Scratch/README.md), [03 neural network](../03_AI-Basics-Neural-Networks/README.md) |
| 5 Serving and hardware | Runs the model fast and cheaply enough | vLLM, llama.cpp, Ollama, Magnitude, TensorRT-LLM; Qualcomm AI Engine Direct (QNN) for the Hexagon NPU | [09 LLM path, steps 10–12](../09_LLM-Engineering-Path/README.md) |
| 6 Data and training | Prepares data, trains and evaluates models | Hugging Face datasets, PyTorch, LoRA/QLoRA | [09 LLM path, steps 5–8](../09_LLM-Engineering-Path/README.md) |
| 7 Operations | Shows what the system actually did and what it cost | Traces (OpenTelemetry), evaluation sets, dashboards | `trace.jsonl` in [04](../05_Build-Agent-From-Scratch/README.md) |
| 8 Governance | Who may build and use what, and how risk is controlled | NIST AI RMF, ISO/IEC 42001, EU AI Act | Section 5 below |

## 2. Which architecture for which use case

### 2.1 Decision flow

Start at the top. Each "yes" adds one layer of complexity, so stop as early as you can.

```mermaid
flowchart TD
    S([New AI use case]) --> Q1{"Can fixed rules or a<br/>classic ML model solve it?<br/>(structured data, clear labels)"}
    Q1 -- yes --> C1["Rules or classic ML<br/>cheapest, explainable, runs anywhere"]
    Q1 -- no --> Q2{"Does it need your own<br/>or recent knowledge?"}
    Q2 -- no --> C2["Prompted LLM<br/>(prompt engineering only)"]
    Q2 -- yes --> C3["LLM + RAG"]
    C2 & C3 --> Q3{"Must it take actions<br/>or use systems?"}
    Q3 -- no --> D1([Done: assistant / Q&A])
    Q3 -- yes --> C4["Single agent + tools (MCP)<br/>+ guardrails"]
    C4 --> Q4{"Several distinct skills, or<br/>independent checks needed?"}
    Q4 -- no --> D2([Done: agent])
    Q4 -- yes --> C5["Workflow or multi-agent team<br/>(supervisor, reviewer, vote)"]
    C5 --> D3([Done: MAS])
    C1 & C3 & C4 & C5 -.-> Q5{"Data may not leave the<br/>device or company?"}
    Q5 -- yes --> C6["Self-hosted open model,<br/>or on-device (edge / NPU)"]
    C2 & C3 -.-> Q6{"Need a fixed style, format<br/>or domain language?"}
    Q6 -- yes --> C7["Fine-tune (LoRA)<br/>on top of the base model"]
```

### 2.2 Use cases and the architecture that fits

| Use case | Architecture that fits | Why | Main alternative | Try it here |
|---|---|---|---|---|
| Q&A over your documents (manuals, standards, PDFs) | **LLM + RAG** | The facts stay in your documents, are always current, and come with a source | Long-context prompt (simple, but costly per question); fine-tuning (bad for facts) | [07 PDF chatbot](../07_PDF-Chatbot-Own-Model-FirstLesson/README.md) |
| Assistant that does things (tickets, files, calendars, test benches) | **Single agent + tools** (MCP) + human approval | One loop is easy to test and to audit | Fixed workflow (more predictable when the steps never change) | [05 agent](../05_Build-Agent-From-Scratch/README.md), [15 MCP](../15_MCP-Demo/README.md) |
| Multi-step work with checks (incident triage, research reports, code review) | **Multi-agent: supervisor + reviewer** | Separate roles, and independent checks catch errors and lies | One agent with a checklist prompt (cheaper, weaker checks) | [06 MAS](../06_Build-MAS-From-Scratch/README.md), [11 Simple MAS](../11_Simple%20MAS/README.md) |
| Fixed output style or domain jargon (report templates, requirement wording) | **Fine-tuning (LoRA)** + prompt | Teaches *how* to write, not *what is true* | Few-shot examples in the prompt (no training at all) | [09 LLM path, steps 7–9](../09_LLM-Engineering-Path/README.md) |
| Sensor or network anomaly detection (CAN IDS, predictive maintenance) | **Classic ML / small neural network**, not an LLM | Numbers in, label out: fast, cheap, explainable, real-time | Rules and thresholds (zero training, easy to certify) | [03 my-ai-project](../03_AI-Basics-Neural-Networks/my-ai-project/README.md), [13 Backprop MAS](../13_Backprop_Detection_MAS/README.md) |
| On-device AI (car ECU, Dragon Q6A, phone) | **Quantised small model on the NPU** | No cloud link, low latency, data stays local | Cloud API (bigger model, but needs a connection and sends data out) | [QCS6490 board](../../03_Security-Architecture/Qualcomm-QCS6490/README.md) |
| Camera perception (ADAS, inspection) | **Vision model (CNN / vision transformer) on the edge** | Real-time, a fixed set of classes | Multimodal LLM (flexible, but slow and hard to certify) | – |
| Coding help on your repo | **LLM + repository context + tools** (agent in the IDE) | Needs your code as context and must run tests | Chat without tools (copy-paste, no verification) | – |
| Distributed decisions between many devices (fleets, swarms) | **Consensus among agents with resilient voting** | No single point of failure; tolerates bad nodes | Central server (simpler, but a single point of trust) | [14 MAS consensus lab](../14_MAS-Consensus-Attack-Lab/README.md) |

## 3. Alternatives: how to choose

### 3.1 Giving the model knowledge

| Option | How it works | Best for | Weak at | Cost |
|---|---|---|---|---|
| **Prompt engineering** | Instructions and examples in the prompt | Format, tone, simple tasks | Anything the model doesn't know | Lowest |
| **Long context** | Paste the whole document into the prompt | One-off questions on a few documents | Many or large documents (cost and speed per question) | Per question |
| **RAG** | Search your documents, put the best passages in the prompt | Large, changing knowledge; answers that need a source | Questions that need the *whole* corpus at once | Indexing, plus per question |
| **Fine-tuning (LoRA/QLoRA)** | Train extra weights on your examples | Style, format, domain language, a smaller and cheaper model | Facts that change (retrain each time); citing sources | Training run |
| **Pre-training** | Train a model from zero | Labs with huge data and compute budgets | Everyone else | Very high |

A common answer is **RAG for facts, plus a little fine-tuning for style**.

### 3.2 Where the model runs

| Option | Pros | Cons | Typical use |
|---|---|---|---|
| **Cloud API** (Claude, GPT, Gemini) | Strongest models, no hardware, fast to start | Data leaves your network, cost per token, needs internet, vendor dependency | Prototypes, general assistants, most business apps |
| **Self-hosted open model** (vLLM, llama.cpp, Ollama, Magnitude) | Data stays inside, fixed cost, full control, works offline | You run and patch it; models are usually weaker than the best cloud ones | Confidential data, regulated industries, labs |
| **On-device / edge** (NPU, quantised 1–8 B models) | No connection, lowest latency, privacy | Small models, limited memory, hardware-specific tooling | Cars, phones, industrial controllers, Dragon Q6A |
| **Hybrid** | A small local model for routine work and a cloud model for hard cases | Two systems to secure, plus a routing decision | Assistants with a privacy tier |

### 3.3 How the work is organised

| Option | When it fits | Watch out for |
|---|---|---|
| **Single LLM call** | One step: summarise, classify, rewrite | None of the agent risks; the simplest option |
| **Fixed workflow / chain** | The steps are always the same (extract → check → report) | Can't adapt when a step fails |
| **Single agent** | Open-ended task, few tools | Loops, wrong tool choices: needs step limits and guardrails |
| **Supervisor / multi-agent** | Distinct skills, independent review | More cost and latency; insecure messages between agents (OWASP ASI07); failures that spread from agent to agent (ASI08) |
| **Decentralised consensus** | No central trust is allowed | Byzantine agents: needs resilient aggregation (W-MSR, see [13](../14_MAS-Consensus-Attack-Lab/README.md)) |

### 3.4 Build it yourself or use a framework

| | From scratch (projects 02, 04–06) | Framework (LangGraph, CrewAI, AutoGen/AG2, LlamaIndex, Semantic Kernel, vendor agent SDKs) |
|---|---|---|
| Learning | You see and control every step | The internals are hidden |
| Speed to build | Slower | Fast: many connectors are ready |
| Security review | Small code you fully understand | Large dependency tree (supply-chain risk, OWASP ASI04) |
| Fits | Learning, safety-critical or embedded systems, research prototypes | Business apps with many integrations |

## 4. Security in AI

Each layer from section 1 has its own attacks. The diagram shows **where** each attack enters (red) and **which control** stops it (green). The IDs are from the OWASP Top 10 for LLM applications (2025, `LLM01`–`LLM10`) and the OWASP Top 10 for Agentic Applications (2026, `ASI01`–`ASI10`).

```mermaid
flowchart LR
    subgraph ATT["Attacks"]
        direction TB
        A1["Direct prompt injection<br/>jailbreak · LLM01"]
        A2["Indirect prompt injection<br/>in docs, web, emails · LLM01 / ASI01"]
        A3["Data and model poisoning<br/>LLM04"]
        A4["Supply chain: weights,<br/>libraries, MCP servers · LLM03 / ASI04"]
        A5["Memory and context<br/>poisoning · ASI06"]
        A6["Tool misuse, excessive<br/>agency · LLM06 / ASI02"]
        A7["Spoofed or tampered<br/>agent messages · ASI07"]
        A8["Sensitive data leakage,<br/>system prompt leakage · LLM02 / LLM07"]
        A9["Model extraction, denial of<br/>service, cost abuse · LLM10"]
    end
    subgraph SYS["AI system"]
        direction TB
        L1["1 Interface"]
        L2["2 Orchestration<br/>agent / MAS"]
        L3["3 Knowledge, memory, tools"]
        L4["4 Model"]
        L5["5 Serving"]
        L6["6 Data and training"]
    end
    subgraph DEF["Controls"]
        direction TB
        D1["Input and output filters,<br/>rate limits, auth"]
        D2["Least privilege, allowlists,<br/>human approval, sandboxing"]
        D3["Treat tool output as data,<br/>content provenance"]
        D4["Signed messages, agent<br/>identity, replay checks"]
        D5["Verify and vote:<br/>reviewer agents, diversity"]
        D6["Data provenance, signed models<br/>(safetensors, hashes), AI-BOM"]
        D7["Logging, tracing,<br/>red teaming, monitoring"]
    end
    A1 --> L1
    A2 --> L3
    A5 --> L3
    A6 --> L2
    A7 --> L2
    A3 --> L6
    A4 --> L4
    A8 --> L1
    A9 --> L5
    L1 --- D1
    L2 --- D2
    L2 --- D4
    L2 --- D5
    L3 --- D3
    L4 --- D6
    L6 --- D6
    L5 --- D7
    classDef atk fill:#ffebee,stroke:#c62828,color:#000;
    classDef def fill:#e8f5e9,stroke:#2e7d32,color:#000;
    classDef sys fill:#e3f2fd,stroke:#1565c0,color:#000;
    class A1,A2,A3,A4,A5,A6,A7,A8,A9 atk;
    class D1,D2,D3,D4,D5,D6,D7 def;
    class L1,L2,L3,L4,L5,L6 sys;
```

### 4.1 Threat → defence → where to practise it

The full list (41 attacks, each with a concrete test) and a release checklist are in [02 Attacks and what to check](02_Attacks-and-Checklist.md).


| Threat | Layer | What happens | Defence | Practise it |
|---|---|---|---|---|
| Prompt injection, direct (LLM01) | Interface | The user talks the model out of its rules | Policies enforced in **code**, not only in the prompt; output checks | [10 AI agents from zero, step 05](../10_AI-Agents-From-Zero/05_one_attack/README.md) |
| Prompt injection, indirect / agent goal hijack (LLM01, ASI01) | Knowledge | A document, web page or email hides instructions the agent follows | Mark tool and retrieved output as data; human approval for actions | [05 demo 5](../05_Build-Agent-From-Scratch/README.md) |
| Tool misuse, excessive agency (LLM06, ASI02, ASI03) | Orchestration | The agent uses a real tool for harm, or holds broad credentials | Allowlist per agent, least-privilege credentials, approval for side effects, sandboxed code execution (ASI05) | [05 guardrails](../05_Build-Agent-From-Scratch/README.md), [15 MCP](../15_MCP-Demo/README.md) |
| Memory and context poisoning (ASI06) | Knowledge | False facts are planted in memory or in the vector database and change later answers | Check who may write to memory; keep the source of each fact; expire old facts | [10 step 04 memory](../10_AI-Agents-From-Zero/04_agent_memory/README.md) |
| Insecure messages between agents (ASI07) | Orchestration | Spoofing, tampering or replay between agents | Signed messages, identity per agent, replay and role checks | [06 bus attacks](../06_Build-MAS-From-Scratch/README.md) |
| Compromised agent, cascading failure, rogue agent (ASI08, ASI10) | Orchestration | One agent lies or hides results; the error spreads | Independent verification, diversity, voting, the ability to remove an agent | [06 attack matrix](../06_Build-MAS-From-Scratch/README.md), [14 consensus](../14_MAS-Consensus-Attack-Lab/README.md) |
| Human-agent trust exploitation (ASI09) | Interface | The agent's summary persuades a person to approve something unsafe | Show the raw action and arguments in the approval prompt, not only the agent's summary | [05 `ask_human`](../05_Build-Agent-From-Scratch/main.py) |
| Data and model poisoning (LLM04) | Data and training | Bad training samples plant a backdoor or bias | Data provenance, dataset review, held-out evaluation, anomaly checks | [13 Backprop MAS](../13_Backprop_Detection_MAS/README.md) |
| Supply chain (LLM03, ASI04) | Models, tools | Malicious weights (pickle files), libraries or MCP servers | `safetensors`, pinned and hashed downloads, AI-BOM/SBOM, review MCP servers before use | [15 MCP](../15_MCP-Demo/README.md) |
| Sensitive data and system prompt leakage (LLM02, LLM07) | Interface, model | Secrets come out in answers, or are memorised from training data | Don't put secrets in prompts or training data; redact output; access control on RAG | [04 security note](../04_Build-LLM-From-Scratch/README.md) |
| Unbounded consumption, model extraction (LLM10) | Serving | Cost explosion, denial of service, copying the model through many queries | Rate limits, quotas, step limits, monitoring | [05 `max_steps`](../05_Build-Agent-From-Scratch/README.md) |

**The rule behind every row:** an LLM can be talked into anything, so **the security boundary must be code outside the model**: permissions, validation, approval and verification. A prompt instruction alone is not a security control.

## 5. Frameworks and regulation

| Framework | What it gives you | Link |
|---|---|---|
| OWASP Top 10 for LLM Applications 2025 | The 10 main risks of LLM apps (`LLM01`–`LLM10`) | [genai.owasp.org](https://genai.owasp.org/llm-top-10/) |
| OWASP Top 10 for Agentic Applications 2026 | The 10 main risks of autonomous agents (`ASI01`–`ASI10`), published December 2025 | [genai.owasp.org](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) |
| MITRE ATLAS | Attack techniques against AI systems, in the style of ATT&CK, with case studies | [atlas.mitre.org](https://atlas.mitre.org/) |
| NIST AI RMF 1.0 and NIST AI 600-1 (generative AI profile) | Risk management: Govern, Map, Measure, Manage | [nist.gov](https://www.nist.gov/itl/ai-risk-management-framework) |
| ISO/IEC 42001 | AI management system (certifiable, like ISO 27001 for AI) | [iso.org](https://www.iso.org/standard/81230.html) |
| ISO/PAS 8800 | Safety of AI in road vehicles | [iso.org](https://www.iso.org/standard/83303.html) |
| EU AI Act (with the 2026 AI Omnibus changes) | Risk-based law. The high-risk obligations now apply from **2 December 2027** for Annex III systems and **2 August 2028** for AI in regulated products (Annex I, e.g. vehicles and machinery). | [FPF timeline](https://fpf.org/blog/the-ai-act-implementation-timeline-what-changes-under) |

How this connects to the rest of the repo:
- The [Cyber Resilience Act](../../20_Regulatory/CRA/README.md) also applies to AI products with digital elements.
- [16 NIST](../../16_NIST-Cybersecurity/README.md) covers the other NIST publications.
- [100 AI paid premium certifications](../100_AI-Paid-Premium-Certifications/README.md) lists the AI-security certifications.

## 6. Automotive and embedded view

| Question | Typical answer in a vehicle or ECU |
|---|---|
| Where does the AI run? | On-device (NPU/GPU on the SoC) for anything safety-related or real-time; cloud only for comfort features such as voice assistants |
| Which model type? | Classic ML or small CNNs for detection (IDS, perception); small quantised LLMs for in-car assistants |
| How is it secured? | Secure boot and signed model files ([QCS6490 secure boot](../../03_Security-Architecture/Qualcomm-QCS6490/README.md)), models running inside isolation (TEE or hypervisor), OTA updates under UN R156 |
| How is it certified? | ISO 26262 and ISO 21448 (SOTIF) for safety, ISO/PAS 8800 for AI-specific safety, ISO/SAE 21434 for cybersecurity, EU AI Act Annex I timeline |
| What's still hard? | Proving that a learned model is safe; adversarial inputs (stickers on signs, spoofed CAN frames); updating models without re-certifying everything |

## References

| Source | Used for |
|---|---|
| [OWASP: Top 10 for Agentic Applications 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/), with the [Cycode summary of ASI01–ASI10](https://cycode.com/blog/owasp-top-10-agentic-applications/) | `ASI` IDs and names |
| [OWASP: Top 10 for LLM Applications 2025](https://genai.owasp.org/llm-top-10/) | `LLM` IDs |
| [Future of Privacy Forum: AI Act timeline under the AI Omnibus](https://fpf.org/blog/the-ai-act-implementation-timeline-what-changes-under), [Orrick: Digital Omnibus finalised (July 2026)](https://www.orrick.com/en/Insights/2026/07/EU-AI-Act-Update-Digital-Omnibus-Finalizes-8-Compliance-Changes) | High-risk dates 2 Dec 2027 / 2 Aug 2028 |
| [MITRE ATLAS](https://atlas.mitre.org/), [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) | Frameworks |
| Projects 02–15 in this folder | The hands-on links in every table |
