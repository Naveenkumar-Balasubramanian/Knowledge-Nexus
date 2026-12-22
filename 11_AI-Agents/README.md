# AI Agents

> [!WARNING]
> **Heads-up: how this content was made.** The information here is gathered from **publicly available documents**: vendor and standards documentation, open-source projects and papers, linked in each page's references. It was researched and written **with the help of Claude**, Anthropic's AI assistant. It can contain mistakes or be out of date, so check the linked original sources before you rely on it, especially for hardware steps marked ⛔ and for security decisions.

Large language models, agents built on them, multi-agent systems, and how they are attacked and defended.

| Project | What it is | Start with |
|---|---|---|
| [01_AI-Trends.md](01_AI-Trends.md) | **Keep up with AI:** newsletters to follow (TLDR AI and its 13 sister editions, AI Secret, The Rundown AI / Robotics / Tech), each with its link | [Page](01_AI-Trends.md) |
| [01_Python-For-Beginners](01_Python-For-Beginners/) | **Start here if you are new to Python.** 23 short runnable lessons (variables to classes, files, errors, decorators, testing, NumPy) with pictures, a C/C++ comparison and VS Code / Visual Studio set-up | [README](01_Python-For-Beginners/README.md) |
| [02_AI-Basics-Neural-Networks](02_AI-Basics-Neural-Networks/) | How an AI project is structured, and how a neural network learns (forward pass, loss, backprop, gradient descent) with a runnable NumPy network; VS Code and Visual Studio set-ups | [README](02_AI-Basics-Neural-Networks/README.md) |
| [03_PDF-Chatbot-Own-Model-FirstLesson](03_PDF-Chatbot-Own-Model-FirstLesson/) | **Lesson 1.** Step list: chatbot over your PDFs with a downloaded model (RAG + LoRA), your own GPT trained from scratch, and an MCP server, with a query router | [README](03_PDF-Chatbot-Own-Model-FirstLesson/README.md) |
| [04_PDF-Agents-To-MAS-SecondLesson](04_PDF-Agents-To-MAS-SecondLesson/) | **Lesson 2.** Grow the Lesson 1 chatbot into one agent (runnable), then memory, MCP tools, a writer-critic pair, a team with an orchestrator, an agent-to-agent protocol, evaluation and attacks | [README](04_PDF-Agents-To-MAS-SecondLesson/README.md) |
| [05_LLM-Engineering-Path](05_LLM-Engineering-Path/) | 19 hands-on steps from tokenization to production deployment, with a flow diagram | [README](05_LLM-Engineering-Path/README.md) |
| [06_AI-Agents-From-Zero](06_AI-Agents-From-Zero/) | 8-step course: Python, LLMs, fine-tuning, agents, memory, prompt-injection attacks, multi-agent systems. Runs locally with Ollama. Slides in `docs/` | [README](06_AI-Agents-From-Zero/README.md) |
| [07_Simple MAS](07_Simple%20MAS) | Planner, Researcher, Writer and Reviewer agents with three backends: demo, Claude API, local model | [HOW_TO_RUN](07_Simple%20MAS/HOW_TO_RUN.md) |
| [08_Tiny_LLM_Agent](08_Tiny_LLM_Agent/) | A miniature GPT written in numpy, used as the brain of a CAN-bus attack detector | [README](08_Tiny_LLM_Agent/README.md) |
| [09_Backprop_Detection_MAS](09_Backprop_Detection_MAS/) | 20 backprop-trained detector agents voting on CAN-bus attacks | [README](09_Backprop_Detection_MAS/README.md) |
| [10_MAS-Consensus-Attack-Lab](10_MAS-Consensus-Attack-Lab/) | Distributed consensus under Byzantine attack, with the W-MSR defense | [README](10_MAS-Consensus-Attack-Lab/README.md) |
| [11_MCP-Demo](11_MCP-Demo/) | Small MCP demo: a fake "garage" server (tools, resources, prompt), a client, an agent with a rule-based or Claude brain, Claude Desktop and VS Code set-up, and the security lessons (input validation, allowlist, confirm-before-write, tool poisoning) | [README](11_MCP-Demo/README.md) |
| [100_AI-Certifications](100_AI-Certifications/) | All major AI certifications (AWS, Microsoft, Google, NVIDIA, Databricks, Oracle, Anthropic, CompTIA, ISACA, IAPP) plus offensive AI red-teaming certs (TryHackMe, HTB, OffSec, SecOps Group, Practical DevSecOps, GIAC, EC-Council) with fees, exam length, study hours and a suggested path | [README](100_AI-Certifications/README.md) |

Also here:

- [Basics.md](Basics.md): reading list of papers and visual explainers on LLMs.
- [Development-Hints.md](../Development-Hints.md): Git and VS Code commands (repository root).

## Related

- [Cryptography](../06_Cryptography/) and [Cyberattacks](../12_Cyberattacks/) for the security background.
