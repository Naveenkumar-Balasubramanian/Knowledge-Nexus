# AI attacks: the complete map

> [!WARNING]
> **Heads-up: how this content was made.** This page and its diagrams were made **with the help of Claude** (Anthropic's AI assistant). The 41 attacks are the ones described, with tests and defences, in [50 Attacks and what to check](../50_AI_Architecture/02_Attacks-and-Checklist.md). The MITRE ATLAS matrix is drawn from MITRE's official data, release **2026.12** (23 December 2026), Apache License 2.0, Copyright MITRE.

[← AI agents](../README.md) · Full details for every attack: [50 Attacks and what to check](../50_AI_Architecture/02_Attacks-and-Checklist.md) · Every MITRE ATLAS technique: [MITRE ATLAS](MITRE-ATLAS.md) · Kinds of models: [Models](../Models/README.md)

Two pictures of **every attack on an AI system**:

| Diagram | What it shows | Best for |
|---|---|---|
| [**1. AI attack map**](#1-ai-attack-map-where-each-attack-hits) | Our **41 attacks** in 7 groups, placed on the part of the AI system each one hits, with who the attacker is, OWASP tags and MITRE ATLAS IDs | Designing and reviewing **your** system: what to protect, where |
| [**2. MITRE ATLAS matrix**](#2-mitre-atlas-matrix-every-known-technique) | **All 141 techniques and 99 sub-techniques** in MITRE ATLAS, under the 17 attacker goals (tactics), with the maturity of each and which of our 41 attacks map to it | Threat-modelling a **whole attack chain**, and speaking the same language as SOC and red teams |

## 1. AI attack map: where each attack hits

[![AI attack map: 41 attacks on an AI system](ai_attack_map.png)](ai_attack_map.svg)

*Click the picture to open the full-size SVG.*

### How to read it

- **The middle row is the AI system**, left to right, in the order data flows through it:
  - **Build time:** training data → model and packages → the server or device the model is deployed to.
  - **Run time:** user input → context (RAG index, memory) → the **LLM / model** (dark box) → output → tools and MCP → other agents.
  - The line under the row shows that the server or device *runs* the model.
- **The seven coloured panels are the attack groups (A to G).** A dashed line joins each panel to the part of the system it attacks.
- **The tags on each attack:**
  - **grey:** OWASP Top 10 for LLM Applications 2025 (**LLM01–LLM10**) and OWASP Top 10 for Agentic Applications 2026 (**ASI01–ASI10**). Attacks with no grey tag (mostly the edge and embedded ones) are in neither list;
  - **blue:** MITRE ATLAS techniques. `T0051.000` means `AML.T0051.000`, "LLM Prompt Injection: Direct".
- **The bottom row is the attacker:** six kinds of attacker, and which attacks each one uses.

### The seven groups

| Group | Attacks | What it hits | In one sentence | Details |
|---|---|---|---|---|
| **A** Input and prompt | 5 | User input | The attacker *types* the attack: jailbreaks, prompt extraction, hidden or encoded instructions | [A1–A5](../50_AI_Architecture/02_Attacks-and-Checklist.md#a-input-and-prompt-attacks) |
| **B** Data, retrieval and memory | 5 | Context (RAG, memory) | The attack is *hidden in content* the AI reads or remembers | [B1–B5](../50_AI_Architecture/02_Attacks-and-Checklist.md#b-data-retrieval-and-memory-attacks) |
| **C** Tools, MCP and harness | 10 | Tools and actions | The AI is tricked into *doing* harm: sending, deleting, running code, leaking | [C1–C10](../50_AI_Architecture/02_Attacks-and-Checklist.md#c-tool-mcp-and-harness-attacks) |
| **D** Multi-agent | 6 | Other agents | One agent, real or fake, *misleads the team* | [D1–D6](../50_AI_Architecture/02_Attacks-and-Checklist.md#d-multi-agent-attacks) |
| **E** Model, training and supply chain | 5 | Training data, model files, packages | The model is *poisoned or stolen before it runs* | [E1–E5](../50_AI_Architecture/02_Attacks-and-Checklist.md#e-model-training-and-supply-chain-attacks) |
| **F** Serving, privacy and output | 5 | The model and its output | The model *leaks, is copied, is fooled* or is wrongly trusted | [F1–F5](../50_AI_Architecture/02_Attacks-and-Checklist.md#f-serving-privacy-and-output-quality-attacks) |
| **G** Edge, embedded and automotive | 5 | The server or device | Someone with *the device in hand* tampers with the model or its sensors | [G1–G5](../50_AI_Architecture/02_Attacks-and-Checklist.md#g-edge-embedded-and-automotive-ai-attacks) |
| **Total** | **41** | | | |

### Three things the map shows

1. **Most attacks don't touch the model itself.** Only group F attacks the model directly. Everything else attacks what goes *in* (A, B, E), what comes *out* (C), the agents *around* it (D) or the hardware *under* it (G). So most of the defence is ordinary security engineering: access control, least privilege, signing, sandboxing and input validation.
2. **The further right, the bigger the damage.** An attack on the input produces a bad answer. The same attack carried through to tools and other agents produces a bad *action*: money sent, files deleted, a vehicle command issued. That's why groups C and D need approval steps, allowlists and signed messages.
3. **Injection comes in many doors.** LLM01 (prompt injection) appears in A1, A3, A4, A5 and B1. Blocking only what the user types is not enough: documents, web pages, images, tool results and other agents carry it too.

## 2. MITRE ATLAS matrix: every known technique

**MITRE ATLAS** (Adversarial Threat Landscape for Artificial-Intelligence Systems) is MITRE's public knowledge base of how attackers go after AI systems, built from real incidents and research. It works like MITRE ATT&CK:

- **Tactics** are the attacker's goals, the columns, in the order an attack usually runs: from Reconnaissance to Impact.
- **Techniques** are the ways to reach a goal; **sub-techniques** (`.000`, `.001`…) are specific variants.
- **Maturity** (the coloured dot): **red** = *Realized*, used in real attacks; **orange** = *Demonstrated*, shown by researchers; **grey** = *Feasible*, possible in theory.
- **Badges** (A1, C6…) mark the techniques that our 41 attacks map to; those cells are in bold.

[![The complete MITRE ATLAS matrix, release 2026.12](atlas_matrix.png)](atlas_matrix.svg)

*Click the picture to open the full-size SVG. Every technique, with its sub-techniques and a link to MITRE's description, is also listed in tables on the [MITRE ATLAS page](MITRE-ATLAS.md).*

### Our 41 attacks and ATLAS: how they fit together

- **Our map is a subset, seen from the defender's side.** It groups attacks by *the part of your system* you must protect. ATLAS groups the same attacks by *the attacker's goal*, and adds every step around them.
- **ATLAS covers the whole attack chain.** Many ATLAS techniques have no badge: Reconnaissance, Resource Development, Discovery, Collection and Command and Control are the attacker's preparation and follow-up steps. They matter when you threat-model a complete incident ("how would someone get from a public chatbot to our model weights?"), and when you write detection rules for a SOC.
- **Our map covers some things ATLAS files elsewhere or doesn't single out**, such as model rollback (G2) and approval fatigue (C9), which ATLAS treats under broader techniques.
- **Use both IDs in reports.** OWASP IDs say *what is weak* in an application; ATLAS IDs say *what the attacker did*. An incident report or a red-team finding is clearer with both, for example "B1: indirect prompt injection (LLM01, AML.T0051.001)".

## Redraw the diagrams

Both diagrams are generated by short scripts, so they stay in step with the checklist and with MITRE's data:

```bash
python make_attack_map.py        # 1. writes ai_attack_map.svg
python make_atlas_matrix.py      # 2. writes atlas_matrix.svg and MITRE-ATLAS.md
rsvg-convert -w 3000 ai_attack_map.svg -o ai_attack_map.png      # optional: PNGs for the README
rsvg-convert -w 4400 atlas_matrix.svg  -o atlas_matrix.png
```

- **To add one of our attacks:** add a line to `GROUPS` in `make_attack_map.py`, with its OWASP and ATLAS IDs. Add the same attack, with its test and defence, to [the checklist](../50_AI_Architecture/02_Attacks-and-Checklist.md).
- **To move to a newer ATLAS release:** MITRE publishes a new release every month. Regenerate `atlas_2026_12.json` from [atlas-data](https://github.com/mitre-atlas/atlas-data) (file `dist/ATLAS-latest.yaml`). `make_atlas_matrix.py` stops with an error if one of our ATLAS IDs no longer exists.

## Where to practise

| Attack group | Hands-on in this repo |
|---|---|
| A, B (injection) | [10 step 05: one attack](../10_AI-Agents-From-Zero/05_one_attack/README.md), [05 agent demo 5](../05_Build-Agent-From-Scratch/README.md) |
| C (tools, MCP) | [05 agent experiments](../05_Build-Agent-From-Scratch/EXPERIMENTS.md), [15 MCP demo](../15_MCP-Demo/README.md) |
| D (multi-agent) | [06 Build MAS: `--bus-attacks`, `--matrix`](../06_Build-MAS-From-Scratch/README.md), [14 Consensus attack lab](../14_MAS-Consensus-Attack-Lab/README.md) |
| E, F (model, evasion) | [13 Backprop detection MAS](../13_Backprop_Detection_MAS/README.md), [03 experiments (overfitting)](../03_AI-Basics-Neural-Networks/EXPERIMENTS.md) |
| G (edge, automotive) | [QCS6490 secure boot](../../03_Security-Architecture/Qualcomm-QCS6490/README.md), [SoC hardware attacks](../../18_SoC-Hardware-Attacks/01-Attack-Types.md) |

Only attack systems you own, or the fake data and isolated labs in this repo.

[← Back to AI agents](../README.md)
