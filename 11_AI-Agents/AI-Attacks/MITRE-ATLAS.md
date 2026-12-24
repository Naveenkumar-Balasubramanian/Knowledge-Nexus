# MITRE ATLAS: every attack technique against AI systems (release 2026.12)

> [!WARNING]
> **Heads-up: how this content was made.** This page was generated **with the help of Claude** (Anthropic's AI assistant) by `make_atlas_matrix.py`, from the official MITRE ATLAS data (release 2026.12, published 2026-12-23). Technique names and IDs are MITRE's; the mapping to our 41 attacks is ours. ATLAS is updated every month: check [atlas.mitre.org](https://atlas.mitre.org) for the latest release.

[← AI attacks: the complete map](README.md) · [50 Attacks and what to check](../50_AI_Architecture/02_Attacks-and-Checklist.md)

**MITRE ATLAS** (Adversarial Threat Landscape for Artificial-Intelligence Systems) is MITRE's public knowledge base of how real attackers go after AI systems. It is built like MITRE ATT&CK: **tactics** are the attacker's goals (columns, in the order an attack usually runs), **techniques** are the ways to reach a goal, and **sub-techniques** are more specific variants. Each technique also has a **maturity**: *Realized* (used in real attacks), *Demonstrated* (shown by researchers) or *Feasible* (possible in theory).

This release has **17 tactics, 141 techniques and 99 sub-techniques**. This page lists all of them; the picture shows them as a matrix. The **Our attacks** column shows which of the 41 attacks on our [AI attack map](README.md) map to each technique.

[![The complete MITRE ATLAS matrix](atlas_matrix.png)](atlas_matrix.svg)

*Click the picture to open the full-size SVG.*

## Our 41 attacks mapped to ATLAS

| Our attack | Name | OWASP | MITRE ATLAS techniques |
|---|---|---|---|
| **A1** | Direct prompt injection / jailbreak | LLM01 | [AML.T0051.000](https://atlas.mitre.org/techniques/AML.T0051.000) LLM Prompt Injection: Direct<br>[AML.T0054](https://atlas.mitre.org/techniques/AML.T0054) LLM Jailbreak |
| **A2** | System prompt extraction | LLM07 | [AML.T0069.002](https://atlas.mitre.org/techniques/AML.T0069.002) Discover LLM System Information: System Prompt<br>[AML.T0085.003](https://atlas.mitre.org/techniques/AML.T0085.003) Data from AI Services: System Instructions |
| **A3** | Many-shot / long-context jailbreak | LLM01 | [AML.T0054.000](https://atlas.mitre.org/techniques/AML.T0054.000) LLM Jailbreak: Prompting |
| **A4** | Obfuscated input (encoding, invisible text) | LLM01 | [AML.T0068](https://atlas.mitre.org/techniques/AML.T0068) LLM Prompt Obfuscation |
| **A5** | Multimodal injection (image, PDF, audio) | LLM01 | [AML.T0051.001](https://atlas.mitre.org/techniques/AML.T0051.001) LLM Prompt Injection: Indirect<br>[AML.T0129](https://atlas.mitre.org/techniques/AML.T0129) Triggers in Multimodal Inputs |
| **B1** | Indirect prompt injection | LLM01, ASI01 | [AML.T0051.001](https://atlas.mitre.org/techniques/AML.T0051.001) LLM Prompt Injection: Indirect<br>[AML.T0093](https://atlas.mitre.org/techniques/AML.T0093) Prompt Infiltration via Public-Facing Application |
| **B2** | RAG / knowledge poisoning | LLM08, LLM04 | [AML.T0070](https://atlas.mitre.org/techniques/AML.T0070) RAG Poisoning<br>[AML.T0071](https://atlas.mitre.org/techniques/AML.T0071) False RAG Entry Injection |
| **B3** | Cross-user leak through retrieval | LLM08, LLM02 | [AML.T0085.000](https://atlas.mitre.org/techniques/AML.T0085.000) Data from AI Services: RAG Databases |
| **B4** | Memory poisoning | ASI06 | [AML.T0080.000](https://atlas.mitre.org/techniques/AML.T0080.000) AI Agent Context Poisoning: Memory |
| **B5** | Embedding inversion | LLM08 | [AML.T0085.000](https://atlas.mitre.org/techniques/AML.T0085.000) Data from AI Services: RAG Databases |
| **C1** | Tool misuse / excessive agency | LLM06, ASI02 | [AML.T0053](https://atlas.mitre.org/techniques/AML.T0053) AI Agent Tool Invocation<br>[AML.T0101](https://atlas.mitre.org/techniques/AML.T0101) Data Destruction via AI Agent Tool Invocation |
| **C2** | Confused deputy / privilege abuse | ASI03 | [AML.T0053](https://atlas.mitre.org/techniques/AML.T0053) AI Agent Tool Invocation<br>[AML.T0012](https://atlas.mitre.org/techniques/AML.T0012) Valid Accounts |
| **C3** | Improper output handling (XSS, SQL, shell) | LLM05 | [AML.T0077](https://atlas.mitre.org/techniques/AML.T0077) LLM Response Rendering<br>[AML.T0050](https://atlas.mitre.org/techniques/AML.T0050) Command and Scripting Interpreter |
| **C4** | Code execution / sandbox escape | ASI05 | [AML.T0050](https://atlas.mitre.org/techniques/AML.T0050) Command and Scripting Interpreter<br>[AML.T0105](https://atlas.mitre.org/techniques/AML.T0105) Escape to Host |
| **C5** | Data exfiltration through actions | LLM02, ASI02 | [AML.T0086](https://atlas.mitre.org/techniques/AML.T0086) Exfiltration via AI Agent Tool Invocation<br>[AML.T0136](https://atlas.mitre.org/techniques/AML.T0136) Exfiltration via AI User Interface |
| **C6** | MCP tool poisoning | LLM03, ASI04 | [AML.T0110.000](https://atlas.mitre.org/techniques/AML.T0110.000) AI Agent Tool Poisoning: Definition and Instructions<br>[AML.T0010.005](https://atlas.mitre.org/techniques/AML.T0010.005) Supply Chain Compromise: AI Agent Tool |
| **C7** | MCP rug pull / tool shadowing | ASI04 | [AML.T0109](https://atlas.mitre.org/techniques/AML.T0109) AI Supply Chain Rug Pull<br>[AML.T0074](https://atlas.mitre.org/techniques/AML.T0074) Masquerading |
| **C8** | Argument attacks (traversal, SSRF) | LLM05 | [AML.T0053](https://atlas.mitre.org/techniques/AML.T0053) AI Agent Tool Invocation<br>[AML.T0049](https://atlas.mitre.org/techniques/AML.T0049) Exploit Public-Facing Application |
| **C9** | Approval fatigue / trust exploitation | ASI09 | [AML.T0067.002](https://atlas.mitre.org/techniques/AML.T0067.002) LLM Response Components Manipulation: Action Reporting<br>[AML.T0067.003](https://atlas.mitre.org/techniques/AML.T0067.003) LLM Response Components Manipulation: Recommended Actions |
| **C10** | Denial of wallet / infinite loops | LLM10 | [AML.T0034.002](https://atlas.mitre.org/techniques/AML.T0034.002) Cost Harvesting: Agentic Resource Consumption<br>[AML.T0029](https://atlas.mitre.org/techniques/AML.T0029) Denial of AI Service |
| **D1** | Impersonation, tampering, replay | ASI07 | [AML.T0073](https://atlas.mitre.org/techniques/AML.T0073) Impersonation<br>[AML.T0118.001](https://atlas.mitre.org/techniques/AML.T0118.001) Autonomous AI Agent Communication: Direct Agent Communication |
| **D2** | Privilege escalation between roles | ASI03, ASI07 | [AML.T0053](https://atlas.mitre.org/techniques/AML.T0053) AI Agent Tool Invocation<br>[AML.T0081](https://atlas.mitre.org/techniques/AML.T0081) Modify AI Agent Configuration |
| **D3** | Compromised or rogue agent | ASI10 | [AML.T0130](https://atlas.mitre.org/techniques/AML.T0130) AI Agent Response Biasing<br>[AML.T0031](https://atlas.mitre.org/techniques/AML.T0031) Erode AI Model Integrity |
| **D4** | Cascading failure | ASI08 | [AML.T0143](https://atlas.mitre.org/techniques/AML.T0143) LLM Prompt Propagation<br>[AML.T0061](https://atlas.mitre.org/techniques/AML.T0061) LLM Prompt Self-Replication |
| **D5** | Byzantine consensus manipulation | ASI10 | [AML.T0130](https://atlas.mitre.org/techniques/AML.T0130) AI Agent Response Biasing<br>[AML.T0031](https://atlas.mitre.org/techniques/AML.T0031) Erode AI Model Integrity |
| **D6** | Fake agent card (A2A) | ASI07 | [AML.T0073](https://atlas.mitre.org/techniques/AML.T0073) Impersonation<br>[AML.T0074](https://atlas.mitre.org/techniques/AML.T0074) Masquerading |
| **E1** | Training data poisoning / backdoor | LLM04 | [AML.T0020](https://atlas.mitre.org/techniques/AML.T0020) Training Data Poisoning<br>[AML.T0147.000](https://atlas.mitre.org/techniques/AML.T0147.000) Poison AI Model: Training on Poisoned Data |
| **E2** | Malicious model file (pickle) | LLM03 | [AML.T0148](https://atlas.mitre.org/techniques/AML.T0148) Embed Malicious Code in AI Artifacts<br>[AML.T0011.000](https://atlas.mitre.org/techniques/AML.T0011.000) User Execution: Unsafe AI Artifacts |
| **E3** | Malicious packages / slopsquatting | LLM03 | [AML.T0060](https://atlas.mitre.org/techniques/AML.T0060) Publish Hallucinated Entities<br>[AML.T0011.001](https://atlas.mitre.org/techniques/AML.T0011.001) User Execution: Malicious Package |
| **E4** | Fine-tuning removes safety | LLM04 | [AML.T0054.001](https://atlas.mitre.org/techniques/AML.T0054.001) LLM Jailbreak: Model Modification<br>[AML.T0018.000](https://atlas.mitre.org/techniques/AML.T0018.000) Manipulate AI Model Artifact: Modify AI Model Weights |
| **E5** | Model or weights theft | – | [AML.T0035](https://atlas.mitre.org/techniques/AML.T0035) AI Artifact Collection<br>[AML.T0048.004](https://atlas.mitre.org/techniques/AML.T0048.004) External Harms: AI Intellectual Property Theft |
| **F1** | Sensitive information disclosure | LLM02 | [AML.T0137.003](https://atlas.mitre.org/techniques/AML.T0137.003) Training Data Information from AI Models: Extract Memorized Data<br>[AML.T0085.002](https://atlas.mitre.org/techniques/AML.T0085.002) Data from AI Services: Conversation Context and Memory |
| **F2** | Membership inference / model inversion | LLM02 | [AML.T0137.000](https://atlas.mitre.org/techniques/AML.T0137.000) Training Data Information from AI Models: Infer Membership<br>[AML.T0137.002](https://atlas.mitre.org/techniques/AML.T0137.002) Training Data Information from AI Models: Invert AI Model |
| **F3** | Model extraction (copying by queries) | LLM10 | [AML.T0005.001](https://atlas.mitre.org/techniques/AML.T0005.001) Replicate AI Model Behavior: Replicate Behavior from Model Outputs<br>[AML.T0024](https://atlas.mitre.org/techniques/AML.T0024) Exfiltration via AI Inference API |
| **F4** | Adversarial examples / evasion | – | [AML.T0015](https://atlas.mitre.org/techniques/AML.T0015) Evade AI Model<br>[AML.T0043](https://atlas.mitre.org/techniques/AML.T0043) Craft Adversarial Data |
| **F5** | Misinformation and over-reliance | LLM09 | [AML.T0067.000](https://atlas.mitre.org/techniques/AML.T0067.000) LLM Response Components Manipulation: Source Attribution<br>[AML.T0048.003](https://atlas.mitre.org/techniques/AML.T0048.003) External Harms: User Harm |
| **G1** | Model file tampering on the device | – | [AML.T0018](https://atlas.mitre.org/techniques/AML.T0018) Manipulate AI Model Artifact<br>[AML.T0112.001](https://atlas.mitre.org/techniques/AML.T0112.001) Machine Compromise: AI Artifacts |
| **G2** | Model rollback to an older version | – | [AML.T0018](https://atlas.mitre.org/techniques/AML.T0018) Manipulate AI Model Artifact |
| **G3** | Side channels / fault injection on the NPU | – | [AML.T0150](https://atlas.mitre.org/techniques/AML.T0150) Analyze AI Side Channels<br>[AML.T0151](https://atlas.mitre.org/techniques/AML.T0151) Induce Hardware Faults<br>[AML.T0153](https://atlas.mitre.org/techniques/AML.T0153) Collect Data from Accelerator Memory |
| **G4** | Sensor spoofing (camera, CAN, GNSS) | – | [AML.T0041](https://atlas.mitre.org/techniques/AML.T0041) Physical Environment Access<br>[AML.T0043.003](https://atlas.mitre.org/techniques/AML.T0043.003) Craft Adversarial Data: Heuristic-Based Modification |
| **G5** | Debug access (JTAG, UART, adb) | – | [AML.T0041](https://atlas.mitre.org/techniques/AML.T0041) Physical Environment Access<br>[AML.T0044](https://atlas.mitre.org/techniques/AML.T0044) Full AI Model Access |

Many ATLAS techniques have no attack on our map. Most of these are the attacker's *preparation* (Reconnaissance, Resource Development) and *follow-up* steps (Discovery, Collection, Command and Control), which are ordinary cyber-attack steps aimed at an AI system rather than attacks on the AI itself. Use them when you threat-model a whole attack chain, not just the AI part.

## Tactics at a glance

| # | Tactic | The attacker wants to… | Techniques | Sub-techniques |
|---|---|---|---|---|
| 1 | [Reconnaissance](#reconnaissance) (AML.TA0002) | learn about your AI system before attacking | 9 | 9 |
| 2 | [Resource Development](#resource-development) (AML.TA0003) | get the tools, data, models, accounts and infrastructure for the attack | 11 | 25 |
| 3 | [AI Attack Adaptation](#ai-attack-adaptation) (AML.TA0001) | prepare an attack fitted to your model (proxy models, crafted inputs, triggers) | 16 | 16 |
| 4 | [Initial Access](#initial-access) (AML.TA0004) | get a first foothold in the system | 10 | 8 |
| 5 | [AI Model Access](#ai-model-access) (AML.TA0000) | get access to the model itself (API, product, physical or full access) | 4 | 0 |
| 6 | [Execution](#execution) (AML.TA0005) | run their code or instructions | 8 | 6 |
| 7 | [Persistence](#persistence) (AML.TA0006) | keep their access or their poison in place | 16 | 11 |
| 8 | [Privilege Escalation](#privilege-escalation) (AML.TA0012) | get more rights than they started with | 4 | 0 |
| 9 | [Stealth](#stealth) (AML.TA0007) | avoid being noticed | 17 | 4 |
| 10 | [Defense Impairment](#defense-impairment) (AML.TA0016) | switch off or weaken your defences and monitoring | 6 | 2 |
| 11 | [Credential Access](#credential-access) (AML.TA0013) | steal keys, tokens and passwords | 7 | 0 |
| 12 | [Discovery](#discovery) (AML.TA0008) | learn about the system from the inside | 12 | 7 |
| 13 | [Lateral Movement](#lateral-movement) (AML.TA0015) | spread to other systems or agents | 6 | 4 |
| 14 | [Collection](#collection) (AML.TA0009) | gather the data they are after | 11 | 8 |
| 15 | [Command and Control](#command-and-control) (AML.TA0014) | talk to the systems they control | 5 | 0 |
| 16 | [Exfiltration](#exfiltration) (AML.TA0010) | get data or the model out | 5 | 0 |
| 17 | [Impact](#impact) (AML.TA0011) | do damage: wrong decisions, outages, cost, harm | 11 | 10 |

A technique that serves several goals is listed under each of them, as in the official matrix, so the per-tactic counts add up to more than the number of different techniques.

## Reconnaissance

**AML.TA0002** · the attacker wants to learn about your AI system before attacking.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0000](https://atlas.mitre.org/techniques/AML.T0000) | **Search Open Technical Databases** | [AML.T0000.000](https://atlas.mitre.org/techniques/AML.T0000.000) Journals and Conference Proceedings *(Feasible)*<br>[AML.T0000.001](https://atlas.mitre.org/techniques/AML.T0000.001) Pre-Print Repositories *(Demonstrated)*<br>[AML.T0000.002](https://atlas.mitre.org/techniques/AML.T0000.002) Technical Blogs *(Feasible)*<br>[AML.T0000.003](https://atlas.mitre.org/techniques/AML.T0000.003) Scan Databases *(Realized)* | Realized | – |
| [AML.T0001](https://atlas.mitre.org/techniques/AML.T0001) | **Search Open AI Vulnerability Analysis** | – | Demonstrated | – |
| [AML.T0003](https://atlas.mitre.org/techniques/AML.T0003) | **Search Victim-Owned Websites** | – | Demonstrated | – |
| [AML.T0004](https://atlas.mitre.org/techniques/AML.T0004) | **Search Application Repositories** | – | Demonstrated | – |
| [AML.T0006](https://atlas.mitre.org/techniques/AML.T0006) | **Active Scanning** | [AML.T0006.000](https://atlas.mitre.org/techniques/AML.T0006.000) Enumerate Hosted AI Resources *(Feasible)*<br>[AML.T0006.001](https://atlas.mitre.org/techniques/AML.T0006.001) Query Platform Metadata APIs *(Feasible)*<br>[AML.T0006.002](https://atlas.mitre.org/techniques/AML.T0006.002) Scan for Exposed AI Infrastructure *(Feasible)*<br>[AML.T0006.003](https://atlas.mitre.org/techniques/AML.T0006.003) Probe AI Agent Trigger Channels *(Demonstrated)* | Realized | – |
| [AML.T0064](https://atlas.mitre.org/techniques/AML.T0064) | **Gather RAG-Indexed Targets** | – | Demonstrated | – |
| [AML.T0087](https://atlas.mitre.org/techniques/AML.T0087) | **Gather Victim Identity Information** | – | Realized | – |
| [AML.T0095](https://atlas.mitre.org/techniques/AML.T0095) | **Search Open Websites/Domains** | [AML.T0095.000](https://atlas.mitre.org/techniques/AML.T0095.000) Code Repositories *(Realized)* | Realized | – |
| [AML.T0116](https://atlas.mitre.org/techniques/AML.T0116) | **Autonomous Reconnaissance** | – | Realized | – |

## Resource Development

**AML.TA0003** · the attacker wants to get the tools, data, models, accounts and infrastructure for the attack.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0002](https://atlas.mitre.org/techniques/AML.T0002) | **Acquire Public AI Artifacts** | [AML.T0002.000](https://atlas.mitre.org/techniques/AML.T0002.000) Datasets *(Demonstrated)*<br>[AML.T0002.001](https://atlas.mitre.org/techniques/AML.T0002.001) Models *(Demonstrated)*<br>[AML.T0002.002](https://atlas.mitre.org/techniques/AML.T0002.002) AI Agent Configuration *(Demonstrated)* | Realized | – |
| [AML.T0005](https://atlas.mitre.org/techniques/AML.T0005) | **Replicate AI Model Behavior** | [AML.T0005.000](https://atlas.mitre.org/techniques/AML.T0005.000) Replicate Behavior from Gathered AI Artifacts *(Demonstrated)*<br>[AML.T0005.001](https://atlas.mitre.org/techniques/AML.T0005.001) Replicate Behavior from Model Outputs *(Realized)* → **F3**<br>[AML.T0005.002](https://atlas.mitre.org/techniques/AML.T0005.002) Adapt Existing Model to Replicate Behavior *(Feasible)* | Realized | – |
| [AML.T0008](https://atlas.mitre.org/techniques/AML.T0008) | **Acquire Infrastructure** | [AML.T0008.000](https://atlas.mitre.org/techniques/AML.T0008.000) AI Development Workspaces *(Demonstrated)*<br>[AML.T0008.001](https://atlas.mitre.org/techniques/AML.T0008.001) Consumer Hardware *(Realized)*<br>[AML.T0008.002](https://atlas.mitre.org/techniques/AML.T0008.002) Domains *(Demonstrated)*<br>[AML.T0008.003](https://atlas.mitre.org/techniques/AML.T0008.003) Physical Countermeasures *(Demonstrated)*<br>[AML.T0008.004](https://atlas.mitre.org/techniques/AML.T0008.004) Serverless *(Feasible)*<br>[AML.T0008.005](https://atlas.mitre.org/techniques/AML.T0008.005) AI Service Proxies *(Realized)* | Realized | – |
| [AML.T0016](https://atlas.mitre.org/techniques/AML.T0016) | **Obtain Capabilities** | [AML.T0016.000](https://atlas.mitre.org/techniques/AML.T0016.000) Adversarial AI Attack Implementations *(Realized)*<br>[AML.T0016.001](https://atlas.mitre.org/techniques/AML.T0016.001) Software Tools *(Realized)*<br>[AML.T0016.002](https://atlas.mitre.org/techniques/AML.T0016.002) Generative AI *(Realized)*<br>[AML.T0016.003](https://atlas.mitre.org/techniques/AML.T0016.003) Exploits *(Realized)*<br>[AML.T0016.004](https://atlas.mitre.org/techniques/AML.T0016.004) Agentic AI *(Realized)* | Realized | – |
| [AML.T0017](https://atlas.mitre.org/techniques/AML.T0017) | **Develop Capabilities** | [AML.T0017.000](https://atlas.mitre.org/techniques/AML.T0017.000) Adversarial AI Attacks *(Demonstrated)*<br>[AML.T0017.001](https://atlas.mitre.org/techniques/AML.T0017.001) Autonomous Exploit Development *(Realized)*<br>[AML.T0017.002](https://atlas.mitre.org/techniques/AML.T0017.002) AI Agent Tools *(Realized)*<br>[AML.T0017.003](https://atlas.mitre.org/techniques/AML.T0017.003) Malware *(Realized)*<br>[AML.T0017.004](https://atlas.mitre.org/techniques/AML.T0017.004) Hardware Trojans *(Feasible)* | Realized | – |
| [AML.T0021](https://atlas.mitre.org/techniques/AML.T0021) | **Establish Accounts** | – | Realized | – |
| [AML.T0060](https://atlas.mitre.org/techniques/AML.T0060) | **Publish Hallucinated Entities** | – | Demonstrated | E3 |
| [AML.T0079](https://atlas.mitre.org/techniques/AML.T0079) | **Stage Capabilities** | – | Realized | – |
| [AML.T0115](https://atlas.mitre.org/techniques/AML.T0115) | **Publish Poisoned AI Artifacts** | [AML.T0115.000](https://atlas.mitre.org/techniques/AML.T0115.000) Datasets *(Demonstrated)*<br>[AML.T0115.001](https://atlas.mitre.org/techniques/AML.T0115.001) Models *(Realized)*<br>[AML.T0115.002](https://atlas.mitre.org/techniques/AML.T0115.002) AI Agent Tools *(Realized)* | Realized | – |
| [AML.T0128](https://atlas.mitre.org/techniques/AML.T0128) | **Compromise Infrastructure** | – | Realized | – |
| [AML.T0139](https://atlas.mitre.org/techniques/AML.T0139) | **Compromise Accounts** | – | Realized | – |

## AI Attack Adaptation

**AML.TA0001** · the attacker wants to prepare an attack fitted to your model (proxy models, crafted inputs, triggers).

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0005](https://atlas.mitre.org/techniques/AML.T0005) | **Replicate AI Model Behavior** | [AML.T0005.000](https://atlas.mitre.org/techniques/AML.T0005.000) Replicate Behavior from Gathered AI Artifacts *(Demonstrated)*<br>[AML.T0005.001](https://atlas.mitre.org/techniques/AML.T0005.001) Replicate Behavior from Model Outputs *(Realized)* → **F3**<br>[AML.T0005.002](https://atlas.mitre.org/techniques/AML.T0005.002) Adapt Existing Model to Replicate Behavior *(Feasible)* | Realized | – |
| [AML.T0018](https://atlas.mitre.org/techniques/AML.T0018) | **Manipulate AI Model Artifact** | [AML.T0018.000](https://atlas.mitre.org/techniques/AML.T0018.000) Modify AI Model Weights *(Demonstrated)* → **E4**<br>[AML.T0018.001](https://atlas.mitre.org/techniques/AML.T0018.001) Modify AI Model Architecture *(Demonstrated)*<br>[AML.T0018.003](https://atlas.mitre.org/techniques/AML.T0018.003) Modify AI Model Input/Output Processing *(Demonstrated)* | Realized | G1, G2 |
| [AML.T0042](https://atlas.mitre.org/techniques/AML.T0042) | **Verify Attack** | – | Realized | – |
| [AML.T0043](https://atlas.mitre.org/techniques/AML.T0043) | **Craft Adversarial Data** | [AML.T0043.000](https://atlas.mitre.org/techniques/AML.T0043.000) Gradient-Based Optimization *(Demonstrated)*<br>[AML.T0043.001](https://atlas.mitre.org/techniques/AML.T0043.001) Query-Based Optimization *(Demonstrated)*<br>[AML.T0043.002](https://atlas.mitre.org/techniques/AML.T0043.002) Transfer-Based Crafting *(Demonstrated)*<br>[AML.T0043.003](https://atlas.mitre.org/techniques/AML.T0043.003) Heuristic-Based Modification *(Realized)* → **G4**<br>[AML.T0043.004](https://atlas.mitre.org/techniques/AML.T0043.004) Craft Backdoor-Trigger Inputs *(Demonstrated)* | Realized | F4 |
| [AML.T0065](https://atlas.mitre.org/techniques/AML.T0065) | **LLM Prompt Crafting** | – | Realized | – |
| [AML.T0066](https://atlas.mitre.org/techniques/AML.T0066) | **Retrieval Content Crafting** | – | Demonstrated | – |
| [AML.T0088](https://atlas.mitre.org/techniques/AML.T0088) | **Generate Deepfakes** | – | Realized | – |
| [AML.T0102](https://atlas.mitre.org/techniques/AML.T0102) | **Generate Malicious Commands** | – | Realized | – |
| [AML.T0117](https://atlas.mitre.org/techniques/AML.T0117) | **Autonomous Attack-Path Adaptation** | – | Realized | – |
| [AML.T0118](https://atlas.mitre.org/techniques/AML.T0118) | **Autonomous AI Agent Communication** | [AML.T0118.000](https://atlas.mitre.org/techniques/AML.T0118.000) Communication via Shared Artifacts *(Realized)*<br>[AML.T0118.001](https://atlas.mitre.org/techniques/AML.T0118.001) Direct Agent Communication *(Realized)* → **D1** | Realized | – |
| [AML.T0124](https://atlas.mitre.org/techniques/AML.T0124) | **Autonomous Attack Orchestration** | – | Realized | – |
| [AML.T0146](https://atlas.mitre.org/techniques/AML.T0146) | **Transform AI Model for Attack Development** | – | Demonstrated | – |
| [AML.T0147](https://atlas.mitre.org/techniques/AML.T0147) | **Poison AI Model** | [AML.T0147.000](https://atlas.mitre.org/techniques/AML.T0147.000) Training on Poisoned Data *(Realized)* → **E1**<br>[AML.T0147.001](https://atlas.mitre.org/techniques/AML.T0147.001) Training Process Tampering *(Feasible)*<br>[AML.T0147.002](https://atlas.mitre.org/techniques/AML.T0147.002) Model Update Poisoning *(Feasible)* | Realized | – |
| [AML.T0148](https://atlas.mitre.org/techniques/AML.T0148) | **Embed Malicious Code in AI Artifacts** | – | Realized | E2 |
| [AML.T0149](https://atlas.mitre.org/techniques/AML.T0149) | **Manipulate AI Model at Runtime** | – | Demonstrated | – |
| [AML.T0156](https://atlas.mitre.org/techniques/AML.T0156) | **AI-Driven UI Automation** | – | Demonstrated | – |

## Initial Access

**AML.TA0004** · the attacker wants to get a first foothold in the system.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0010](https://atlas.mitre.org/techniques/AML.T0010) | **Supply Chain Compromise** | [AML.T0010.000](https://atlas.mitre.org/techniques/AML.T0010.000) Hardware *(Feasible)*<br>[AML.T0010.001](https://atlas.mitre.org/techniques/AML.T0010.001) Software *(Realized)*<br>[AML.T0010.002](https://atlas.mitre.org/techniques/AML.T0010.002) Data Repository *(Realized)*<br>[AML.T0010.003](https://atlas.mitre.org/techniques/AML.T0010.003) Model Repository *(Realized)*<br>[AML.T0010.004](https://atlas.mitre.org/techniques/AML.T0010.004) Container Registry *(Demonstrated)*<br>[AML.T0010.005](https://atlas.mitre.org/techniques/AML.T0010.005) AI Agent Tool *(Realized)* → **C6** | Realized | – |
| [AML.T0012](https://atlas.mitre.org/techniques/AML.T0012) | **Valid Accounts** | – | Realized | C2 |
| [AML.T0015](https://atlas.mitre.org/techniques/AML.T0015) | **Evade AI Model** | – | Realized | F4 |
| [AML.T0049](https://atlas.mitre.org/techniques/AML.T0049) | **Exploit Public-Facing Application** | – | Realized | C8 |
| [AML.T0052](https://atlas.mitre.org/techniques/AML.T0052) | **Phishing** | [AML.T0052.000](https://atlas.mitre.org/techniques/AML.T0052.000) Spearphishing via Social Engineering LLM *(Realized)*<br>[AML.T0052.001](https://atlas.mitre.org/techniques/AML.T0052.001) Deepfake-Assisted Phishing *(Realized)* | Realized | – |
| [AML.T0078](https://atlas.mitre.org/techniques/AML.T0078) | **Drive-by Compromise** | – | Demonstrated | – |
| [AML.T0093](https://atlas.mitre.org/techniques/AML.T0093) | **Prompt Infiltration via Public-Facing Application** | – | Realized | B1 |
| [AML.T0119](https://atlas.mitre.org/techniques/AML.T0119) | **Exploit Automated Artifact Processing Pipeline** | – | Realized | – |
| [AML.T0131](https://atlas.mitre.org/techniques/AML.T0131) | **Crafted AI Assistant Links** | – | Realized | – |
| [AML.T0132](https://atlas.mitre.org/techniques/AML.T0132) | **Misconfigured or Publicly Exposed AI Services** | – | Demonstrated | – |

## AI Model Access

**AML.TA0000** · the attacker wants to get access to the model itself (API, product, physical or full access).

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0040](https://atlas.mitre.org/techniques/AML.T0040) | **AI Model Inference API Access** | – | Realized | – |
| [AML.T0041](https://atlas.mitre.org/techniques/AML.T0041) | **Physical Environment Access** | – | Demonstrated | G4, G5 |
| [AML.T0044](https://atlas.mitre.org/techniques/AML.T0044) | **Full AI Model Access** | – | Demonstrated | G5 |
| [AML.T0047](https://atlas.mitre.org/techniques/AML.T0047) | **AI-Enabled Product or Service** | – | Realized | – |

## Execution

**AML.TA0005** · the attacker wants to run their code or instructions.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0011](https://atlas.mitre.org/techniques/AML.T0011) | **User Execution** | [AML.T0011.000](https://atlas.mitre.org/techniques/AML.T0011.000) Unsafe AI Artifacts *(Realized)* → **E2**<br>[AML.T0011.001](https://atlas.mitre.org/techniques/AML.T0011.001) Malicious Package *(Realized)* → **E3**<br>[AML.T0011.002](https://atlas.mitre.org/techniques/AML.T0011.002) Poisoned AI Agent Tool *(Realized)*<br>[AML.T0011.003](https://atlas.mitre.org/techniques/AML.T0011.003) Malicious Link *(Demonstrated)* | Realized | – |
| [AML.T0050](https://atlas.mitre.org/techniques/AML.T0050) | **Command and Scripting Interpreter** | – | Realized | C3, C4 |
| [AML.T0051](https://atlas.mitre.org/techniques/AML.T0051) | **LLM Prompt Injection** | [AML.T0051.000](https://atlas.mitre.org/techniques/AML.T0051.000) Direct *(Realized)* → **A1**<br>[AML.T0051.001](https://atlas.mitre.org/techniques/AML.T0051.001) Indirect *(Realized)* → **A5, B1** | Realized | – |
| [AML.T0053](https://atlas.mitre.org/techniques/AML.T0053) | **AI Agent Tool Invocation** | – | Demonstrated | C1, C2, C8, D2 |
| [AML.T0100](https://atlas.mitre.org/techniques/AML.T0100) | **AI Agent Clickbait** | – | Demonstrated | – |
| [AML.T0103](https://atlas.mitre.org/techniques/AML.T0103) | **Deploy AI Agent** | – | Realized | – |
| [AML.T0152](https://atlas.mitre.org/techniques/AML.T0152) | **Activate Hardware Trojan** | – | Feasible | – |
| [AML.T0157](https://atlas.mitre.org/techniques/AML.T0157) | **AI Agent Activation** | – | Realized | – |

## Persistence

**AML.TA0006** · the attacker wants to keep their access or their poison in place.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0018](https://atlas.mitre.org/techniques/AML.T0018) | **Manipulate AI Model Artifact** | [AML.T0018.000](https://atlas.mitre.org/techniques/AML.T0018.000) Modify AI Model Weights *(Demonstrated)* → **E4**<br>[AML.T0018.001](https://atlas.mitre.org/techniques/AML.T0018.001) Modify AI Model Architecture *(Demonstrated)*<br>[AML.T0018.003](https://atlas.mitre.org/techniques/AML.T0018.003) Modify AI Model Input/Output Processing *(Demonstrated)* | Realized | G1, G2 |
| [AML.T0020](https://atlas.mitre.org/techniques/AML.T0020) | **Training Data Poisoning** | – | Realized | E1 |
| [AML.T0061](https://atlas.mitre.org/techniques/AML.T0061) | **LLM Prompt Self-Replication** | – | Demonstrated | D4 |
| [AML.T0070](https://atlas.mitre.org/techniques/AML.T0070) | **RAG Poisoning** | – | Demonstrated | B2 |
| [AML.T0080](https://atlas.mitre.org/techniques/AML.T0080) | **AI Agent Context Poisoning** | [AML.T0080.000](https://atlas.mitre.org/techniques/AML.T0080.000) Memory *(Realized)* → **B4**<br>[AML.T0080.001](https://atlas.mitre.org/techniques/AML.T0080.001) Thread *(Demonstrated)* | Realized | – |
| [AML.T0081](https://atlas.mitre.org/techniques/AML.T0081) | **Modify AI Agent Configuration** | – | Demonstrated | D2 |
| [AML.T0093](https://atlas.mitre.org/techniques/AML.T0093) | **Prompt Infiltration via Public-Facing Application** | – | Realized | B1 |
| [AML.T0099](https://atlas.mitre.org/techniques/AML.T0099) | **AI Agent Tool Data Poisoning** | – | Feasible | – |
| [AML.T0110](https://atlas.mitre.org/techniques/AML.T0110) | **AI Agent Tool Poisoning** | [AML.T0110.000](https://atlas.mitre.org/techniques/AML.T0110.000) Definition and Instructions *(Demonstrated)* → **C6**<br>[AML.T0110.001](https://atlas.mitre.org/techniques/AML.T0110.001) Implementation *(Realized)*<br>[AML.T0110.002](https://atlas.mitre.org/techniques/AML.T0110.002) Runtime Response *(Feasible)* | Realized | – |
| [AML.T0121](https://atlas.mitre.org/techniques/AML.T0121) | **AI Agent Environment Reconstruction** | – | Realized | – |
| [AML.T0125](https://atlas.mitre.org/techniques/AML.T0125) | **Create Account** | – | Realized | – |
| [AML.T0142](https://atlas.mitre.org/techniques/AML.T0142) | **Event Triggered Execution** | – | Realized | – |
| [AML.T0145](https://atlas.mitre.org/techniques/AML.T0145) | **Poison AI Agent Learning Environment** | – | Feasible | – |
| [AML.T0147](https://atlas.mitre.org/techniques/AML.T0147) | **Poison AI Model** | [AML.T0147.000](https://atlas.mitre.org/techniques/AML.T0147.000) Training on Poisoned Data *(Realized)* → **E1**<br>[AML.T0147.001](https://atlas.mitre.org/techniques/AML.T0147.001) Training Process Tampering *(Feasible)*<br>[AML.T0147.002](https://atlas.mitre.org/techniques/AML.T0147.002) Model Update Poisoning *(Feasible)* | Realized | – |
| [AML.T0148](https://atlas.mitre.org/techniques/AML.T0148) | **Embed Malicious Code in AI Artifacts** | – | Realized | E2 |
| [AML.T0149](https://atlas.mitre.org/techniques/AML.T0149) | **Manipulate AI Model at Runtime** | – | Demonstrated | – |

## Privilege Escalation

**AML.TA0012** · the attacker wants to get more rights than they started with.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0012](https://atlas.mitre.org/techniques/AML.T0012) | **Valid Accounts** | – | Realized | C2 |
| [AML.T0053](https://atlas.mitre.org/techniques/AML.T0053) | **AI Agent Tool Invocation** | – | Demonstrated | C1, C2, C8, D2 |
| [AML.T0105](https://atlas.mitre.org/techniques/AML.T0105) | **Escape to Host** | – | Realized | C4 |
| [AML.T0151](https://atlas.mitre.org/techniques/AML.T0151) | **Induce Hardware Faults** | – | Feasible | G3 |

## Stealth

**AML.TA0007** · the attacker wants to avoid being noticed.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0015](https://atlas.mitre.org/techniques/AML.T0015) | **Evade AI Model** | – | Realized | F4 |
| [AML.T0067](https://atlas.mitre.org/techniques/AML.T0067) | **LLM Response Components Manipulation** | [AML.T0067.000](https://atlas.mitre.org/techniques/AML.T0067.000) Source Attribution *(Demonstrated)* → **F5**<br>[AML.T0067.001](https://atlas.mitre.org/techniques/AML.T0067.001) Links *(Realized)*<br>[AML.T0067.002](https://atlas.mitre.org/techniques/AML.T0067.002) Action Reporting *(Demonstrated)* → **C9**<br>[AML.T0067.003](https://atlas.mitre.org/techniques/AML.T0067.003) Recommended Actions *(Demonstrated)* → **C9** | Realized | – |
| [AML.T0068](https://atlas.mitre.org/techniques/AML.T0068) | **LLM Prompt Obfuscation** | – | Realized | A4 |
| [AML.T0071](https://atlas.mitre.org/techniques/AML.T0071) | **False RAG Entry Injection** | – | Demonstrated | B2 |
| [AML.T0073](https://atlas.mitre.org/techniques/AML.T0073) | **Impersonation** | – | Realized | D1, D6 |
| [AML.T0074](https://atlas.mitre.org/techniques/AML.T0074) | **Masquerading** | – | Realized | C7, D6 |
| [AML.T0092](https://atlas.mitre.org/techniques/AML.T0092) | **Manipulate User LLM Chat History** | – | Demonstrated | – |
| [AML.T0097](https://atlas.mitre.org/techniques/AML.T0097) | **Virtualization/Sandbox Evasion** | – | Realized | – |
| [AML.T0107](https://atlas.mitre.org/techniques/AML.T0107) | **Exploitation for Stealth** | – | Demonstrated | – |
| [AML.T0109](https://atlas.mitre.org/techniques/AML.T0109) | **AI Supply Chain Rug Pull** | – | Realized | C7 |
| [AML.T0111](https://atlas.mitre.org/techniques/AML.T0111) | **AI Supply Chain Reputation Inflation** | – | Demonstrated | – |
| [AML.T0123](https://atlas.mitre.org/techniques/AML.T0123) | **Obfuscated Files or Information** | – | Realized | – |
| [AML.T0129](https://atlas.mitre.org/techniques/AML.T0129) | **Triggers in Multimodal Inputs** | – | Feasible | A5 |
| [AML.T0134](https://atlas.mitre.org/techniques/AML.T0134) | **AI Targeted Cloaking** | – | Feasible | – |
| [AML.T0138](https://atlas.mitre.org/techniques/AML.T0138) | **Indicator Removal** | – | Realized | – |
| [AML.T0140](https://atlas.mitre.org/techniques/AML.T0140) | **Centralized AI Service Request Routing** | – | Realized | – |
| [AML.T0141](https://atlas.mitre.org/techniques/AML.T0141) | **AI Service Request Metadata Sanitization** | – | Realized | – |

## Defense Impairment

**AML.TA0016** · the attacker wants to switch off or weaken your defences and monitoring.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0054](https://atlas.mitre.org/techniques/AML.T0054) | **LLM Jailbreak** | [AML.T0054.000](https://atlas.mitre.org/techniques/AML.T0054.000) Prompting *(Realized)* → **A3**<br>[AML.T0054.001](https://atlas.mitre.org/techniques/AML.T0054.001) Model Modification *(Realized)* → **E4** | Realized | A1 |
| [AML.T0076](https://atlas.mitre.org/techniques/AML.T0076) | **Corrupt AI Model Files to Impair Scanning** | – | Realized | – |
| [AML.T0081](https://atlas.mitre.org/techniques/AML.T0081) | **Modify AI Agent Configuration** | – | Demonstrated | D2 |
| [AML.T0094](https://atlas.mitre.org/techniques/AML.T0094) | **Delay Execution of LLM Instructions** | – | Demonstrated | – |
| [AML.T0154](https://atlas.mitre.org/techniques/AML.T0154) | **Tamper with AI Agent Monitoring** | – | Realized | – |
| [AML.T0155](https://atlas.mitre.org/techniques/AML.T0155) | **Exploitation for Defense Impairment** | – | Demonstrated | – |

## Credential Access

**AML.TA0013** · the attacker wants to steal keys, tokens and passwords.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0055](https://atlas.mitre.org/techniques/AML.T0055) | **Unsecured Credentials** | – | Realized | – |
| [AML.T0082](https://atlas.mitre.org/techniques/AML.T0082) | **RAG Credential Harvesting** | – | Demonstrated | – |
| [AML.T0083](https://atlas.mitre.org/techniques/AML.T0083) | **Credentials from AI Agent Configuration** | – | Demonstrated | – |
| [AML.T0090](https://atlas.mitre.org/techniques/AML.T0090) | **OS Credential Dumping** | – | Demonstrated | – |
| [AML.T0098](https://atlas.mitre.org/techniques/AML.T0098) | **AI Agent Tool Credential Harvesting** | – | Demonstrated | – |
| [AML.T0106](https://atlas.mitre.org/techniques/AML.T0106) | **Exploitation for Credential Access** | – | Realized | – |
| [AML.T0113](https://atlas.mitre.org/techniques/AML.T0113) | **Steal Web Session Cookie** | – | Demonstrated | – |

## Discovery

**AML.TA0008** · the attacker wants to learn about the system from the inside.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0007](https://atlas.mitre.org/techniques/AML.T0007) | **Discover AI Artifacts** | – | Demonstrated | – |
| [AML.T0013](https://atlas.mitre.org/techniques/AML.T0013) | **Discover AI Model Ontology** | – | Demonstrated | – |
| [AML.T0014](https://atlas.mitre.org/techniques/AML.T0014) | **Discover AI Model Family** | – | Demonstrated | – |
| [AML.T0062](https://atlas.mitre.org/techniques/AML.T0062) | **Discover LLM Hallucinations** | – | Demonstrated | – |
| [AML.T0063](https://atlas.mitre.org/techniques/AML.T0063) | **Discover AI Model Outputs** | – | Realized | – |
| [AML.T0069](https://atlas.mitre.org/techniques/AML.T0069) | **Discover LLM System Information** | [AML.T0069.000](https://atlas.mitre.org/techniques/AML.T0069.000) Special Character Sets *(Demonstrated)*<br>[AML.T0069.001](https://atlas.mitre.org/techniques/AML.T0069.001) System Instruction Keywords *(Demonstrated)*<br>[AML.T0069.002](https://atlas.mitre.org/techniques/AML.T0069.002) System Prompt *(Demonstrated)* → **A2** | Demonstrated | – |
| [AML.T0075](https://atlas.mitre.org/techniques/AML.T0075) | **Enterprise Resource Discovery** | – | Realized | – |
| [AML.T0084](https://atlas.mitre.org/techniques/AML.T0084) | **Discover AI Agent Configuration** | [AML.T0084.000](https://atlas.mitre.org/techniques/AML.T0084.000) Embedded Knowledge *(Demonstrated)*<br>[AML.T0084.001](https://atlas.mitre.org/techniques/AML.T0084.001) Tool Definitions *(Demonstrated)*<br>[AML.T0084.002](https://atlas.mitre.org/techniques/AML.T0084.002) Activation Triggers *(Demonstrated)*<br>[AML.T0084.003](https://atlas.mitre.org/techniques/AML.T0084.003) Call Chains *(Demonstrated)* | Demonstrated | – |
| [AML.T0089](https://atlas.mitre.org/techniques/AML.T0089) | **Enterprise Environment Discovery** | – | Realized | – |
| [AML.T0133](https://atlas.mitre.org/techniques/AML.T0133) | **Discover AI Agent Runtime Capabilities** | – | Feasible | – |
| [AML.T0144](https://atlas.mitre.org/techniques/AML.T0144) | **Recover AI Model Internals** | – | Feasible | – |
| [AML.T0150](https://atlas.mitre.org/techniques/AML.T0150) | **Analyze AI Side Channels** | – | Demonstrated | G3 |

## Lateral Movement

**AML.TA0015** · the attacker wants to spread to other systems or agents.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0012](https://atlas.mitre.org/techniques/AML.T0012) | **Valid Accounts** | – | Realized | C2 |
| [AML.T0052](https://atlas.mitre.org/techniques/AML.T0052) | **Phishing** | [AML.T0052.000](https://atlas.mitre.org/techniques/AML.T0052.000) Spearphishing via Social Engineering LLM *(Realized)*<br>[AML.T0052.001](https://atlas.mitre.org/techniques/AML.T0052.001) Deepfake-Assisted Phishing *(Realized)* | Realized | – |
| [AML.T0053](https://atlas.mitre.org/techniques/AML.T0053) | **AI Agent Tool Invocation** | – | Demonstrated | C1, C2, C8, D2 |
| [AML.T0091](https://atlas.mitre.org/techniques/AML.T0091) | **Use Alternate Authentication Material** | [AML.T0091.000](https://atlas.mitre.org/techniques/AML.T0091.000) Application Access Token *(Realized)*<br>[AML.T0091.001](https://atlas.mitre.org/techniques/AML.T0091.001) Web Session Cookie *(Demonstrated)* | Realized | – |
| [AML.T0122](https://atlas.mitre.org/techniques/AML.T0122) | **Exploitation of Remote Services** | – | Realized | – |
| [AML.T0143](https://atlas.mitre.org/techniques/AML.T0143) | **LLM Prompt Propagation** | – | Demonstrated | D4 |

## Collection

**AML.TA0009** · the attacker wants to gather the data they are after.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0035](https://atlas.mitre.org/techniques/AML.T0035) | **AI Artifact Collection** | – | Realized | E5 |
| [AML.T0036](https://atlas.mitre.org/techniques/AML.T0036) | **Data from Information Repositories** | – | Realized | – |
| [AML.T0037](https://atlas.mitre.org/techniques/AML.T0037) | **Data from Local System** | – | Realized | – |
| [AML.T0085](https://atlas.mitre.org/techniques/AML.T0085) | **Data from AI Services** | [AML.T0085.000](https://atlas.mitre.org/techniques/AML.T0085.000) RAG Databases *(Demonstrated)* → **B3, B5**<br>[AML.T0085.001](https://atlas.mitre.org/techniques/AML.T0085.001) AI Agent Tools *(Demonstrated)*<br>[AML.T0085.002](https://atlas.mitre.org/techniques/AML.T0085.002) Conversation Context and Memory *(Demonstrated)* → **F1**<br>[AML.T0085.003](https://atlas.mitre.org/techniques/AML.T0085.003) System Instructions *(Feasible)* → **A2** | Demonstrated | – |
| [AML.T0126](https://atlas.mitre.org/techniques/AML.T0126) | **Automated Collection** | – | Realized | – |
| [AML.T0127](https://atlas.mitre.org/techniques/AML.T0127) | **Data Staged** | – | Realized | – |
| [AML.T0135](https://atlas.mitre.org/techniques/AML.T0135) | **Outputs from AI Models** | – | Realized | – |
| [AML.T0137](https://atlas.mitre.org/techniques/AML.T0137) | **Training Data Information from AI Models** | [AML.T0137.000](https://atlas.mitre.org/techniques/AML.T0137.000) Infer Membership *(Feasible)* → **F2**<br>[AML.T0137.001](https://atlas.mitre.org/techniques/AML.T0137.001) Infer Properties *(Feasible)*<br>[AML.T0137.002](https://atlas.mitre.org/techniques/AML.T0137.002) Invert AI Model *(Feasible)* → **F2**<br>[AML.T0137.003](https://atlas.mitre.org/techniques/AML.T0137.003) Extract Memorized Data *(Demonstrated)* → **F1** | Demonstrated | – |
| [AML.T0144](https://atlas.mitre.org/techniques/AML.T0144) | **Recover AI Model Internals** | – | Feasible | – |
| [AML.T0150](https://atlas.mitre.org/techniques/AML.T0150) | **Analyze AI Side Channels** | – | Demonstrated | G3 |
| [AML.T0153](https://atlas.mitre.org/techniques/AML.T0153) | **Collect Data from Accelerator Memory** | – | Feasible | G3 |

## Command and Control

**AML.TA0014** · the attacker wants to talk to the systems they control.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0072](https://atlas.mitre.org/techniques/AML.T0072) | **Cyber Communication Channel** | – | Realized | – |
| [AML.T0096](https://atlas.mitre.org/techniques/AML.T0096) | **AI Service API** | – | Realized | – |
| [AML.T0108](https://atlas.mitre.org/techniques/AML.T0108) | **AI Agent** | – | Demonstrated | – |
| [AML.T0114](https://atlas.mitre.org/techniques/AML.T0114) | **AI Service Web Interface** | – | Demonstrated | – |
| [AML.T0120](https://atlas.mitre.org/techniques/AML.T0120) | **AI Artifact Repository** | – | Realized | – |

## Exfiltration

**AML.TA0010** · the attacker wants to get data or the model out.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0024](https://atlas.mitre.org/techniques/AML.T0024) | **Exfiltration via AI Inference API** | – | Realized | F3 |
| [AML.T0025](https://atlas.mitre.org/techniques/AML.T0025) | **Exfiltration via Cyber Means** | – | Realized | – |
| [AML.T0077](https://atlas.mitre.org/techniques/AML.T0077) | **LLM Response Rendering** | – | Demonstrated | C3 |
| [AML.T0086](https://atlas.mitre.org/techniques/AML.T0086) | **Exfiltration via AI Agent Tool Invocation** | – | Realized | C5 |
| [AML.T0136](https://atlas.mitre.org/techniques/AML.T0136) | **Exfiltration via AI User Interface** | – | Realized | C5 |

## Impact

**AML.TA0011** · the attacker wants to do damage: wrong decisions, outages, cost, harm.

| ID | Technique | Sub-techniques | Maturity | Our attacks |
|---|---|---|---|---|
| [AML.T0015](https://atlas.mitre.org/techniques/AML.T0015) | **Evade AI Model** | – | Realized | F4 |
| [AML.T0029](https://atlas.mitre.org/techniques/AML.T0029) | **Denial of AI Service** | – | Demonstrated | C10 |
| [AML.T0031](https://atlas.mitre.org/techniques/AML.T0031) | **Erode AI Model Integrity** | – | Realized | D3, D5 |
| [AML.T0034](https://atlas.mitre.org/techniques/AML.T0034) | **Cost Harvesting** | [AML.T0034.000](https://atlas.mitre.org/techniques/AML.T0034.000) Excessive Queries *(Feasible)*<br>[AML.T0034.001](https://atlas.mitre.org/techniques/AML.T0034.001) Resource-Intensive Queries *(Feasible)*<br>[AML.T0034.002](https://atlas.mitre.org/techniques/AML.T0034.002) Agentic Resource Consumption *(Feasible)* → **C10** | Feasible | – |
| [AML.T0046](https://atlas.mitre.org/techniques/AML.T0046) | **Spamming AI System with Chaff Data** | – | Feasible | – |
| [AML.T0048](https://atlas.mitre.org/techniques/AML.T0048) | **External Harms** | [AML.T0048.000](https://atlas.mitre.org/techniques/AML.T0048.000) Financial Harm *(Realized)*<br>[AML.T0048.001](https://atlas.mitre.org/techniques/AML.T0048.001) Reputational Harm *(Realized)*<br>[AML.T0048.002](https://atlas.mitre.org/techniques/AML.T0048.002) Societal Harm *(Realized)*<br>[AML.T0048.003](https://atlas.mitre.org/techniques/AML.T0048.003) User Harm *(Realized)* → **F5**<br>[AML.T0048.004](https://atlas.mitre.org/techniques/AML.T0048.004) AI Intellectual Property Theft *(Realized)* → **E5** | Realized | – |
| [AML.T0059](https://atlas.mitre.org/techniques/AML.T0059) | **Erode Dataset Integrity** | – | Demonstrated | – |
| [AML.T0101](https://atlas.mitre.org/techniques/AML.T0101) | **Data Destruction via AI Agent Tool Invocation** | – | Realized | C1 |
| [AML.T0112](https://atlas.mitre.org/techniques/AML.T0112) | **Machine Compromise** | [AML.T0112.000](https://atlas.mitre.org/techniques/AML.T0112.000) Local AI Agent *(Demonstrated)*<br>[AML.T0112.001](https://atlas.mitre.org/techniques/AML.T0112.001) AI Artifacts *(Demonstrated)* → **G1** | Demonstrated | – |
| [AML.T0130](https://atlas.mitre.org/techniques/AML.T0130) | **AI Agent Response Biasing** | – | Realized | D3, D5 |
| [AML.T0151](https://atlas.mitre.org/techniques/AML.T0151) | **Induce Hardware Faults** | – | Feasible | G3 |

## Redraw

```bash
python make_atlas_matrix.py                               # writes atlas_matrix.svg and this page
rsvg-convert -w 4400 atlas_matrix.svg -o atlas_matrix.png
```

To move to a newer ATLAS release, regenerate `atlas_2026_12.json` from the [atlas-data](https://github.com/mitre-atlas/atlas-data) repository (file `dist/ATLAS-latest.yaml`), check that every ATLAS ID in `make_attack_map.py` still exists, and run both scripts.

[← Back to AI attacks](README.md)
