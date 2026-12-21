# AI Agents

> [!WARNING]
> **Heads-up: how this content was made.** The information here is gathered from **publicly available documents**: vendor and standards documentation, open-source projects and papers, linked in each page's references. It was researched and written **with the help of Claude**, Anthropic's AI assistant. It can contain mistakes or be out of date, so check the linked original sources before you rely on it, especially for hardware steps marked ⛔ and for security decisions.

Large language models, agents built on them, multi-agent systems, and how they are attacked and defended.

| Project | What it is | Start with |
|---|---|---|
| [01_AI-Basics-Neural-Networks](01_AI-Basics-Neural-Networks/) | **Start here.** How an AI project is structured, and how a neural network learns (forward pass, loss, backprop, gradient descent) with a runnable NumPy network; VS Code and Visual Studio set-ups | [README](01_AI-Basics-Neural-Networks/README.md) |
| [02_PDF-Chatbot-Own-Model-FirstLesson](02_PDF-Chatbot-Own-Model-FirstLesson/) | **Lesson 1.** Step list: chatbot over your PDFs with a downloaded model (RAG + LoRA), your own GPT trained from scratch, and an MCP server, with a query router | [README](02_PDF-Chatbot-Own-Model-FirstLesson/README.md) |
| [03_PDF-Agents-To-MAS-SecondLesson](03_PDF-Agents-To-MAS-SecondLesson/) | **Lesson 2.** Grow the Lesson 1 chatbot into one agent (runnable), then memory, MCP tools, a writer-critic pair, a team with an orchestrator, an agent-to-agent protocol, evaluation and attacks | [README](03_PDF-Agents-To-MAS-SecondLesson/README.md) |
| [04_LLM-Engineering-Path](04_LLM-Engineering-Path/) | 19 hands-on steps from tokenization to production deployment, with a flow diagram | [README](04_LLM-Engineering-Path/README.md) |
| [05_AI-Agents-From-Zero](05_AI-Agents-From-Zero/) | 8-step course: Python, LLMs, fine-tuning, agents, memory, prompt-injection attacks, multi-agent systems. Runs locally with Ollama. Slides in `docs/` | [README](05_AI-Agents-From-Zero/README.md) |
| [06_Simple MAS](06_Simple%20MAS) | Planner, Researcher, Writer and Reviewer agents with three backends: demo, Claude API, local model | [HOW_TO_RUN](06_Simple%20MAS/HOW_TO_RUN.md) |
| [07_Tiny_LLM_Agent](07_Tiny_LLM_Agent/) | A miniature GPT written in numpy, used as the brain of a CAN-bus attack detector | [README](07_Tiny_LLM_Agent/README.md) |
| [08_Backprop_Detection_MAS](08_Backprop_Detection_MAS/) | 20 backprop-trained detector agents voting on CAN-bus attacks | [README](08_Backprop_Detection_MAS/README.md) |
| [09_MAS-Consensus-Attack-Lab](09_MAS-Consensus-Attack-Lab/) | Distributed consensus under Byzantine attack, with the W-MSR defense | [README](09_MAS-Consensus-Attack-Lab/README.md) |
| [100_AI-Certifications](100_AI-Certifications/) | All major AI certifications (AWS, Microsoft, Google, NVIDIA, Databricks, Oracle, Anthropic, CompTIA, ISACA, IAPP) plus offensive AI red-teaming certs (TryHackMe, HTB, OffSec, SecOps Group, Practical DevSecOps, GIAC, EC-Council) with fees, exam length, study hours and a suggested path | [README](100_AI-Certifications/README.md) |

Also here:

- [Basics.md](Basics.md): reading list of papers and visual explainers on LLMs.
- [Development-Hints.md](../Development-Hints.md): Git and VS Code commands (repository root).

## Related

- [Cryptography](../06_Cryptography/) and [Cyberattacks](../12_Cyberattacks/) for the security background.
