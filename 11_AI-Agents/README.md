# AI Agents

> [!WARNING]
> **Heads-up: how this content was made.** The information here is gathered from **publicly available documents**: vendor and standards documentation, open-source projects and papers, linked in each page's references. It was researched and written **with the help of Claude**, Anthropic's AI assistant. It can contain mistakes or be out of date, so check the linked original sources before you rely on it, especially for hardware steps marked ⛔ and for security decisions.

Large language models, agents built on them, multi-agent systems, and how they are attacked and defended.

| Project | What it is | Start with |
|---|---|---|
| [AI-Agents-From-Zero](AI-Agents-From-Zero/) | 8-step course: Python, LLMs, fine-tuning, agents, memory, prompt-injection attacks, multi-agent systems. Runs locally with Ollama. Slides in `docs/` | [README](AI-Agents-From-Zero/README.md) |
| [LLM-Engineering-Path](LLM-Engineering-Path/) | 19 hands-on steps from tokenization to production deployment, with a flow diagram | [README](LLM-Engineering-Path/README.md) |
| [Simple MAS](Simple%20MAS) | Planner, Researcher, Writer and Reviewer agents with three backends: demo, Claude API, local model | [HOW_TO_RUN](Simple%20MAS/HOW_TO_RUN.md) |
| [Tiny_LLM_Agent](Tiny_LLM_Agent/) | A miniature GPT written in numpy, used as the brain of a CAN-bus attack detector | [README](Tiny_LLM_Agent/README.md) |
| [Backprop_Detection_MAS](Backprop_Detection_MAS/) | 20 backprop-trained detector agents voting on CAN-bus attacks | [README](Backprop_Detection_MAS/README.md) |
| [MAS-Consensus-Attack-Lab](MAS-Consensus-Attack-Lab/) | Distributed consensus under Byzantine attack, with the W-MSR defense | [README](MAS-Consensus-Attack-Lab/README.md) |
| [PDF-Chatbot-Own-Model-FirstLesson](PDF-Chatbot-Own-Model-FirstLesson/) | **Lesson 1.** Step list: chatbot over your PDFs with a downloaded model (RAG + LoRA), your own GPT trained from scratch, and an MCP server, with a query router | [README](PDF-Chatbot-Own-Model-FirstLesson/README.md) |
| [PDF-Agents-To-MAS-SecondLesson](PDF-Agents-To-MAS-SecondLesson/) | **Lesson 2.** Grow the Lesson 1 chatbot into one agent (runnable), then memory, MCP tools, a writer-critic pair, a team with an orchestrator, an agent-to-agent protocol, evaluation and attacks | [README](PDF-Agents-To-MAS-SecondLesson/README.md) |

Also here:

- [Basics.md](Basics.md): reading list of papers and visual explainers on LLMs.
- [Development-Hints.md](../Development-Hints.md): Git and VS Code commands (repository root).

## Related

- [Cryptography](../06_Cryptography/) and [Cyberattacks](../12_Cyberattacks/) for the security background.
