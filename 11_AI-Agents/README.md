# AI Agents

> [!WARNING]
> **Heads-up: how this content was made.** The information here is gathered from **publicly available documents**: vendor and standards documentation, open-source projects and papers, linked in each page's references. It was researched and written **with the help of Claude**, Anthropic's AI assistant. It can contain mistakes or be out of date, so check the linked original sources before you rely on it, especially for hardware steps marked ⛔ and for security decisions.

Large language models, agents built on them, multi-agent systems, and how they are attacked and defended.

**New to AI?** Start with [AI and LLMs explained simply](AI-Explained-Simply.md): what AI, LLMs and agents are, in plain words with everyday examples and no maths.

## Learning path

Start at **02** and move right: each project adds one idea on top of the last. 02 shows the whole idea (tokens, training, inference) on 5 sentences; 03–06 build each part properly. The use cases at the bottom show how the pieces combine. 02 has an experiments table in its README, and 03, 04 and 05 each have an `EXPERIMENTS.md` worksheet: change one thing, predict, run, and fill in what really happened.

![Learning AI step by step: what you learn in 02 basic model, 03 my-ai-project, 04 LLM, 05 agent and 06 MAS, and how they combine in real use cases](diagrams/learning_path.svg)

<sub>Picture source: [diagrams/make_learning_path.py](diagrams/make_learning_path.py) (a PNG copy is in the same folder).</sub>

## Projects


| Project | What it is | Start with |
|---|---|---|
| [AI-Explained-Simply](AI-Explained-Simply.md) | **AI and LLMs for everyone:** what AI, machine learning, LLMs and agents are, why AI makes mistakes, where you already meet it, and six habits for using it safely. No maths, no jargon. | [Page](AI-Explained-Simply.md) |
| [AI-Trends](AI-Trends.md) | **Keep up with AI:** newsletters to follow (TLDR AI and its 13 sister editions, AI Secret, The Rundown AI / Robotics / Tech), each with its link | [Page](AI-Trends.md) |
| [01_Python-For-Beginners](01_Python-For-Beginners/) | **Start here if you are new to Python.** 23 short runnable lessons (variables to classes, files, errors, decorators, testing, NumPy) with pictures, a C/C++ comparison and VS Code / Visual Studio set-up | [README](01_Python-For-Beginners/README.md) |
| [02_BasicAIModel](02_BasicAIModel/) | **How AI works in one file:** a next-word model trained on 5 sentences, in pure Python with nothing to install, **plus the same model in C**; a **2-sentence short version** and the 5-sentence full version, each with Visual Studio projects. Tokens, embeddings, softmax, loss, backprop, training loop, greedy and sampled generation, every line explained; one training step printed with all its numbers | [README](02_BasicAIModel/README.md) |
| [03_AI-Basics-Neural-Networks](03_AI-Basics-Neural-Networks/) | How an AI project is structured, and how a neural network learns (forward pass, loss, backprop, gradient descent) with a runnable NumPy network; VS Code and Visual Studio set-ups | [README](03_AI-Basics-Neural-Networks/README.md) |
| [04_Build-LLM-From-Scratch](04_Build-LLM-From-Scratch/) | **Build an LLM from scratch:** BPE tokenizer, attention by hand, a 0.9 M-parameter GPT trained on your own notes on a CPU, text generation, 6 tests | [README](04_Build-LLM-From-Scratch/README.md) |
| [05_Build-Agent-From-Scratch](05_Build-Agent-From-Scratch/) | **Build an agent from scratch:** no framework. Tool registry with JSON schema, ReAct loop, long-term memory, guardrails (allowlist, human approval, trace), prompt-injection demo; offline, Ollama/Magnitude or Claude brain; 17 tests | [README](05_Build-Agent-From-Scratch/README.md) |
| [06_Build-MAS-From-Scratch](06_Build-MAS-From-Scratch/) | **Build a multi-agent system from scratch:** signed message bus (HMAC, replay and role checks), 5 roles, pipeline / supervisor / vote patterns, compromised-agent attack matrix on a CAN log; 9 tests | [README](06_Build-MAS-From-Scratch/README.md) |
| [07_PDF-Chatbot-Own-Model-FirstLesson](07_PDF-Chatbot-Own-Model-FirstLesson/) | **Lesson 1.** Step list: chatbot over your PDFs with a downloaded model (RAG + LoRA), your own GPT trained from scratch, and an MCP server, with a query router | [README](07_PDF-Chatbot-Own-Model-FirstLesson/README.md) |
| [08_PDF-Agents-To-MAS-SecondLesson](08_PDF-Agents-To-MAS-SecondLesson/) | **Lesson 2.** Grow the Lesson 1 chatbot into one agent (runnable), then memory, MCP tools, a writer-critic pair, a team with an orchestrator, an agent-to-agent protocol, evaluation and attacks | [README](08_PDF-Agents-To-MAS-SecondLesson/README.md) |
| [09_LLM-Engineering-Path](09_LLM-Engineering-Path/) | 19 hands-on steps from tokenization to production deployment, with a flow diagram | [README](09_LLM-Engineering-Path/README.md) |
| [10_AI-Agents-From-Zero](10_AI-Agents-From-Zero/) | 8-step course: Python, LLMs, fine-tuning, agents, memory, prompt-injection attacks, multi-agent systems. Runs locally with Ollama. Slides in `docs/` | [README](10_AI-Agents-From-Zero/README.md) |
| [11_Simple MAS](11_Simple%20MAS) | Planner, Researcher, Writer and Reviewer agents with three backends: demo, Claude API, local model | [HOW_TO_RUN](11_Simple%20MAS/HOW_TO_RUN.md) |
| [12_Tiny_LLM_Agent](12_Tiny_LLM_Agent/) | A miniature GPT written in numpy, used as the brain of a CAN-bus attack detector | [README](12_Tiny_LLM_Agent/README.md) |
| [13_Backprop_Detection_MAS](13_Backprop_Detection_MAS/) | 20 backprop-trained detector agents voting on CAN-bus attacks | [README](13_Backprop_Detection_MAS/README.md) |
| [14_MAS-Consensus-Attack-Lab](14_MAS-Consensus-Attack-Lab/) | Distributed consensus under Byzantine attack, with the W-MSR defense | [README](14_MAS-Consensus-Attack-Lab/README.md) |
| [15_MCP-Demo](15_MCP-Demo/) | Small MCP demo: a fake "garage" server (tools, resources, prompt), a client, an agent with a rule-based or Claude brain, Claude Desktop and VS Code set-up, and the security lessons (input validation, allowlist, confirm-before-write, tool poisoning) | [README](15_MCP-Demo/README.md) |
| [16_Fine-Tune-LLM](16_Fine-Tune-LLM/) | **Fine-tune the 04 LLM into a question-answering model:** prompt format and loss masking, full fine-tuning, LoRA written by hand (7.5% of the weights, 272 KB adapter, merge and switch-off), catastrophic forgetting and the replay fix, a backdoor lab (data poisoning), and optional LoRA on a real 135 M model with Hugging Face PEFT. Runs on a CPU | [README](16_Fine-Tune-LLM/README.md) |
| [17_RAG-From-Scratch](17_RAG-From-Scratch/) | **RAG written by hand, fixing project 16's weakness:** BM25 keyword search, embedding search with contrastive training, hybrid search (RRF), a reader model that answers from a document or says "Not in the documents.", closed book vs RAG (unseen facts 8% → 75% right), the helpful-vs-cautious trade-off, and a RAG poisoning lab with a source-filter defence. Runs on a CPU | [README](17_RAG-From-Scratch/README.md) |
| [AI-Attacks](AI-Attacks/) | **All attacks on AI systems in two diagrams:** our 41 attacks on one map (the part of the system each hits, who attacks, OWASP and MITRE ATLAS IDs), and the complete **MITRE ATLAS** matrix (release 2026.12: 17 tactics, 141 techniques, 99 sub-techniques) with [every technique in tables](AI-Attacks/MITRE-ATLAS.md) | [README](AI-Attacks/README.md) |
| [Models](Models/) | **Every kind of AI model and what it is for:** architectures (trees, CNN, transformer, MoE, diffusion, autoencoder, GNN), jobs (chat, reasoning, coding, edge, embeddings, speech, vision, image, guard, cyber), the design choices that make a model fit a job (quantization, LoRA, RAG, reasoning, MoE), the December 2026 landscape, how to choose, models in cars, and security per model kind | [README](Models/README.md) |
| [50_AI_Architecture](50_AI_Architecture/) | **AI architecture:** the 8 layers of an AI system, which architecture fits which use case (RAG, agent, MAS, fine-tuning, classic ML, edge), alternatives compared, and a **Security in AI** diagram; plus [concepts and design](50_AI_Architecture/01_Concepts-and-Design.md) (Gen AI, LLM, RAG, MCP, harness, agents, A2A) and [41 attacks with a checklist](50_AI_Architecture/02_Attacks-and-Checklist.md) | [README](50_AI_Architecture/README.md) |
| [90_AI-Training-and-Certifications](90_AI-Training-and-Certifications/) | **Free AI courses with a badge or certificate:** five starter courses (OpenAI, Databricks, Google, Kaggle; about 7 hours), more AI courses (Anthropic, Hugging Face, IBM, Microsoft, Cisco) and free **AI + cybersecurity** courses (Tigera, Protego, Cisco), each with description, time, credential and link | [README](90_AI-Training-and-Certifications/README.md) |
| [91_AI-Paid-Premium-Certifications](91_AI-Paid-Premium-Certifications/) | All major AI certifications (AWS, Microsoft, Google, NVIDIA, Databricks, Oracle, Anthropic, CompTIA, ISACA, IAPP) plus offensive AI red-teaming certs (TryHackMe, HTB, OffSec, SecOps Group, Practical DevSecOps, GIAC, EC-Council) with fees, exam length, study hours and a suggested path | [README](91_AI-Paid-Premium-Certifications/README.md) |

Also here:

- [Basics.md](Basics.md): reading list of papers and visual explainers on LLMs.
- [Development-Hints.md](../Development-Hints.md): Git and VS Code commands (repository root).

## Related

- [Cryptography](../06_Cryptography/) and [Cyberattacks](../12_Cyberattacks/) for the security background.
