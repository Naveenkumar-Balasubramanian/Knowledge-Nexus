# AI trends: newsletters to follow

[← AI agents](README.md) · Related: [New trends in embedded and automotive security](../14_New-Trends/README.md)

> [!WARNING]
> **Heads-up: how this content was made.** This list was put together **with the help of Claude** (Anthropic's AI assistant), from each newsletter's own website. It was checked in December 2026. Reader numbers are what each newsletter says about itself, and they change often. All the newsletters listed are free to subscribe to.

A short list of daily and weekly newsletters for keeping up with AI: new models, tools, research, robotics and the wider tech industry.

## Newsletters

| # | Newsletter | What it covers | How often | Readers (self-reported) | Link |
|---|---|---|---|---|---|
| 1 | **TLDR AI** | AI news, research papers, new models and tools, as short summaries. Aimed at engineers. | Every weekday | 1.1 million | [tldr.tech/ai](https://tldr.tech/ai) |
| 1a | **TLDR Tech** | Main edition: startups, tech and programming | Daily | – | [tldr.tech](https://tldr.tech) |
| 1b | **TLDR Product Management** | Product management: deep dives, trends, resources | Daily | – | [tldr.tech/product](https://tldr.tech/product) |
| 1c | **TLDR Dev** | Frontend, backend and full-stack web development: tools and trends | Daily | – | [tldr.tech/dev](https://tldr.tech/dev) |
| 1d | **TLDR Crypto** | Crypto and Web3: launches, innovations, market moves | Daily | – | [tldr.tech/crypto](https://tldr.tech/crypto) |
| 1e | **TLDR Design** | Tools, trends and inspiration for designers | Daily | – | [tldr.tech/design](https://tldr.tech/design) |
| 1f | **TLDR Data** | Big data, data science and data engineering | Daily | – | [tldr.tech/data](https://tldr.tech/data) |
| 1g | **TLDR Hardware** | Robotics, semiconductors and hardware engineering | Daily | – | [tldr.tech/hardware](https://tldr.tech/hardware) |
| 1h | **TLDR DevOps** | Tools, trends and insights for DevOps engineers | Daily | – | [tldr.tech/devops](https://tldr.tech/devops) |
| 1i | **TLDR InfoSec** | Information security news, research and tools | Daily | – | [tldr.tech/infosec](https://tldr.tech/infosec) |
| 1j | **TLDR Founders** | Tactics, trends and tools for startup founders | Daily | – | [tldr.tech/founders](https://tldr.tech/founders) |
| 1k | **TLDR Marketing** | Tactics, trends and tools for marketers | Daily | – | [tldr.tech/marketing](https://tldr.tech/marketing) |
| 1l | **TLDR IT** | IT strategy, information security and cloud computing | Daily | – | [tldr.tech/it](https://tldr.tech/it) |
| 1m | **TLDR Fintech** | Financial markets and financial technology | Daily | – | [tldr.tech/fintech](https://tldr.tech/fintech) |
| 2 | **AI Secret** | AI news, tool reports, and using AI at work and in business | Daily | 1.5 million | [aisecret.us](https://aisecret.us) |
| 3 | **The Rundown AI** | Latest AI news (new models, companies, products), why it matters, and how to use it at work | Every weekday | 2 million+ | [therundown.ai](https://www.therundown.ai) |
| 3a | **The Rundown Robotics** | Robotics: humanoids, industrial robots, robot AI models, research | Several times a week | – | [robotnews.therundown.ai](https://robotnews.therundown.ai) |
| 3b | **The Rundown Tech** | Wider tech news: Big Tech, startups, chips, space | Several times a week | 450,000+ | [tech.therundown.ai](https://tech.therundown.ai) |

1a–1m are the other editions of TLDR; their descriptions are paraphrased from TLDR's [newsletters page](https://tldr.tech/newsletters), which says the whole network has 8 million+ readers. 3a and 3b are sister newsletters from the same team as The Rundown AI.

## Important tools, utilities and frameworks

| Description | How it works | Link |
|---|---|---|
| **Run powerful open models on your own hardware.** Magnitude is a free, open-source (Apache 2.0) inference engine. It runs large open models on one ordinary Mac or PC by splitting each model across GPU memory, system RAM and SSD, and loading the parts it needs next ahead of time. It works on Apple Silicon, NVIDIA, AMD and Intel GPUs, or CPU only, on macOS, Linux and Windows. | Built for mixture-of-experts (MoE) models, where only a few of the model's many "experts" run for each token. The GPU keeps the always-used shared layers and the busiest experts, RAM keeps the next busiest, and the SSD holds the rest. While one token is computed, it predicts the experts needed next and moves them up a tier in time. [Diagrams ↓](#how-magnitude-works)<br/><img src="diagrams/magnitude-tiers.png" alt="Magnitude memory tiers: SSD to RAM to GPU VRAM" width="320"/> | [Magnitude](https://magnitude.dev/)<br/><br/>[Local AI models for Mac, Windows and Linux](https://magnitude.dev/models): the open models Magnitude recommends, with the memory each needs |

### How Magnitude works

**1. Where each part of the model lives.** A big MoE model is too large for one GPU. Magnitude keeps the "hot" parts close to the GPU and streams the rest.

```mermaid
flowchart LR
    SSD[("NVMe SSD<br/>rarely used experts<br/>(read-only stream)")] -- "prefetch" --> RAM["System RAM<br/>often-used experts"]
    RAM -- "prefetch" --> VRAM["GPU VRAM<br/>shared layers +<br/>most-used experts"]
    VRAM --> OUT(["next token"])
```

**2. What happens for each token.** Only a small share of the experts is used per token (the site says about 5% in today's large open models). Loading the next ones while the current token is computed hides most of the SSD and RAM delay.

```mermaid
sequenceDiagram
    participant App as Your app or agent<br/>(OpenAI-compatible API)
    participant GPU as GPU: shared layers + cached experts
    participant P as Prefetcher
    participant Mem as RAM / SSD
    App->>GPU: prompt
    loop every token
        GPU->>GPU: run shared layers, router picks a few experts
        GPU->>P: which experts are likely next?
        P->>Mem: fetch predicted experts (SSD to RAM to VRAM)
        Mem-->>GPU: experts ready before they are needed
        GPU-->>App: next token (a small draft model guesses ahead to speed this up)
    end
```

**3. Why it matters for this repo.** A local model needs no API key and sends no data to the cloud. That suits the offline labs here, such as the [PDF chatbot](07_PDF-Chatbot-Own-Model-FirstLesson/README.md) and the [MCP demo](15_MCP-Demo/README.md) agent. Its server also takes OpenAI-style requests, so most agent code can point at it.

Details above come from the Magnitude website (December 2026). The site doesn't say how it predicts the next experts.

## How to use them for this repo

- **Pick one daily newsletter** (TLDR AI or The Rundown AI) so the same stories don't arrive several times.
- **Most useful TLDR editions for this repo:** **1i InfoSec** (vulnerabilities, attacks), **1g Hardware** (semiconductors, robotics) and **1l IT** (cloud, enterprise security).
- **Look for security news:** new model releases, agent and MCP tools, AI supply-chain incidents and jailbreak research. These feed the AI-security parts of this repo: [AI agents](README.md), [AI certifications and offensive AI](101_AI-Paid-Premium-Certifications/README.md), and [15 MCP demo](15_MCP-Demo/README.md).
- **Robotics and automotive:** The Rundown Robotics often covers on-device AI models for robots and humanoids. That is close to edge-AI on boards like the [Dragon Q6A](../03_Security-Architecture/Qualcomm-QCS6490/README.md).
- **Check the source:** newsletters summarise. Before you rely on a claim, open the original paper, vendor post or advisory linked in the issue.

## Add a newsletter or tool

Add a row to the table with the next number. Use a sub-number (1n, 3c, …) for a sister edition of an existing newsletter. Put only the official website in the **Link** column.

For a tool, add a row to the tools table: a short description in the first column and the official website in the **Link** column.
