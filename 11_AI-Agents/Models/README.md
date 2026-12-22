# Models: every kind of AI model, what it is for, and what makes it fit a job

> [!WARNING]
> **Heads-up: how this content was made.** This page was written **with the help of Claude** (Anthropic's AI assistant). The model names in [Part 4](#part-4-the-landscape-in-december-2026) were checked against official pages on **22 December 2026**. Model names change every few weeks, so treat that part as a snapshot and follow the links for the current list. Parts 1–3 and 5–7 explain ideas that don't go out of date.

[← AI agents](../README.md) · New to AI? Start with [AI explained simply](../AI-Explained-Simply.md) · See a model learn: [02 Basic AI model](../02_BasicAIModel/README.md)

"AI model" covers very different things: a 22-million-parameter classifier that spots prompt injection, a model that turns speech into text, one that draws pictures, and a frontier LLM with hundreds of billions of parameters. This page answers three questions:

1. **What kinds of models exist?** ([Part 1](#part-1-model-kinds-by-how-they-are-built): by how they're built.)
2. **What is each one for?** ([Part 2](#part-2-model-kinds-by-the-job-they-do): by the job it does.)
3. **What specific design choice makes a model good at a specific job?** ([Part 3](#part-3-design-choices-that-make-a-model-fit-a-job): the techniques, such as mixture of experts, quantization, LoRA, reasoning and RAG.)

Then: [Part 4](#part-4-the-landscape-in-december-2026) the current models · [Part 5](#part-5-how-to-choose-a-model) how to choose · [Part 6](#part-6-models-in-cars-and-embedded-devices) models in cars and embedded devices · [Part 7](#part-7-security-what-to-check-for-each-kind-of-model) security · [Glossary](#glossary)

## The one idea behind all of them

Every model on this page is the same thing as the [02 Basic AI model](../02_BasicAIModel/README.md): **tables of numbers (parameters) that start random and are adjusted by training** until the model's output matches the examples. ([Where the 56 numbers of that model come from.](../02_BasicAIModel/PARAMETERS.md)) What differs is:

- **what goes in and what comes out** (text, image, sound, numbers, a yes/no);
- **how the tables are connected** (the architecture);
- **what it was trained on, and how**;
- **how it is packaged to run** (size, precision, hardware).

```mermaid
flowchart LR
    subgraph IN[What goes in]
        T1[Text]
        I1[Image or video]
        A1[Sound]
        N1[Numbers: sensor data, CAN frames, prices]
    end
    subgraph OUT[What comes out]
        T2[Text: answer, code, summary]
        C2[A label: spam or not, attack or normal]
        V2[A vector: meaning as numbers, for search]
        I2[Image or video]
        A2[Speech]
        P2[A number or forecast]
        ACT[An action: a tool call]
    end
    T1 -->|LLM| T2
    T1 -->|classifier, guard model| C2
    T1 -->|embedding model| V2
    T1 -->|diffusion model| I2
    T1 -->|text-to-speech| A2
    I1 -->|vision model: detect, segment| C2
    I1 -->|vision-language model| T2
    A1 -->|speech-to-text| T2
    N1 -->|classic ML, anomaly detector| C2
    N1 -->|time-series model| P2
    T2 -->|agent harness| ACT
```

## Part 1: Model kinds by how they are built

The architecture is the **shape** of the tables of numbers and how data flows through them. Each shape is good at a certain kind of data, because its design matches how that data is structured.

| Architecture | How it works, simply | Best for | The design feature that makes it fit | Where in this repo |
|---|---|---|---|---|
| **Linear and logistic regression** | One weighted sum of the inputs | Simple yes/no or number predictions on tables of data | So small it's fully explainable: each weight says how much one input matters | – |
| **Decision trees, random forests, gradient boosting** (XGBoost, LightGBM) | A tree of yes/no questions on the input values; many trees vote | **Tabular data**: fraud scores, sensor logs, CAN-bus features | Handles mixed data types with little preparation, trains in seconds on a CPU, and you can see which feature decided | – |
| **Multi-layer perceptron (MLP)**, a plain neural network | Layers of weighted sums with a bend (ReLU) between them | Small classification and regression problems | Can learn curved, non-linear boundaries that a single weighted sum can't | [03 AI basics](../03_AI-Basics-Neural-Networks/README.md), [13 Backprop detection](../13_Backprop_Detection_MAS/README.md) |
| **Autoencoder** | Squeezes the input into a few numbers, then rebuilds it | **Anomaly detection**: trained only on normal data, it rebuilds attacks badly | High rebuild error = "never seen anything like this": no attack examples needed | – |
| **Convolutional network (CNN)** | Small filters slide over the image and look for local patterns | Images, camera frames, spectrograms of sound | The same filter is reused everywhere, so a pattern is recognised wherever it appears, with few parameters | – |
| **Recurrent network (RNN, LSTM, GRU)** | Reads a sequence one step at a time and keeps a memory | Older choice for sequences: speech, sensor streams | Fixed memory size, so it suits tiny devices; largely replaced by transformers for text | – |
| **Transformer: encoder-only** (BERT family) | Every token looks at every other token in both directions | Understanding text: classifying, tagging, **embeddings**, guard models | Sees the whole input at once, so it builds a good summary of meaning, but it doesn't generate text | – |
| **Transformer: decoder-only** (GPT, Claude, Gemini, Llama, Qwen) | Predicts the next token, each token looking only at the ones before it | **Generating text and code; chat; agents** | One simple training task (next token) scales to huge data, and the same model can then do almost any text task | [02](../02_BasicAIModel/README.md) (the idea), [04 Build an LLM](../04_Build-LLM-From-Scratch/README.md) (a real one) |
| **Transformer: encoder-decoder** (T5, Whisper) | An encoder reads the input, a decoder writes the output | **Turning one thing into another**: translation, speech to text | The input is read completely before the output is written | – |
| **Vision transformer (ViT)** | The image is cut into patches that are treated like tokens | Image understanding; the image "eyes" of multimodal LLMs | Lets images and text share one transformer | – |
| **Mixture of experts (MoE)** | Many sub-networks ("experts"); a router picks a few for each token | Very large LLMs that must still answer quickly and cheaply | Huge total knowledge, but only a fraction of the parameters work on each token | See [Part 3](#part-3-design-choices-that-make-a-model-fit-a-job) |
| **State-space models** (Mamba and hybrids) | A sequence model with a fixed-size running state | Very long inputs, at low memory cost | Cost grows linearly with input length, instead of quadratically as in attention | – |
| **Diffusion model** | Learns to remove noise; generation starts from pure noise | **Images, video, audio**, and some text models | Refines the whole output over many steps, which gives high-quality detail | – |
| **GAN** (generative adversarial network) | A generator and a critic train against each other | Older image generation; synthetic data | Fast generation in one step, but hard to train | – |
| **Graph neural network (GNN)** | Each node updates itself from its neighbours | Networks: molecules, road maps, ECU networks, social graphs | Uses the connections themselves as information | – |
| **Reinforcement-learning policy** | Learns which action earns the most reward by trial | Control, games, robotics; also used to *train* LLMs (RLHF) | Learns from a score, not from right answers | – |

**Rule of thumb:** match the architecture to the shape of the data. Tables → trees. Images → CNN or ViT. Sequences of text → transformer. Normal-only data → autoencoder. Connections → GNN.

## Part 2: Model kinds by the job they do

The same transformer can be trained for very different jobs. This is the view most people need: **"I have this job; which kind of model do I want?"**

| Job | Kind of model | What it is for | What makes it good at the job | Examples (Dec 2026) |
|---|---|---|---|---|
| **General chat and writing** | General LLM (decoder-only transformer) | Answering, drafting, summarising, translating | Huge pre-training, then **instruction tuning** and **RLHF** so it follows requests and refuses harmful ones | Claude, GPT, Gemini; open: Qwen, DeepSeek, Llama, Mistral, Gemma |
| **Hard problems: maths, planning, debugging** | **Reasoning model** | Problems that need many steps | Trained (often with reinforcement learning) to **think step by step before answering**; you can pay for more thinking time | Most frontier LLMs now have an adjustable thinking or effort level |
| **Writing and fixing code** | Coding model or coding-tuned LLM | Code generation, review, refactoring, agents that edit repositories | Extra training on code and on **agentic tasks**: run tests, read errors, try again | Frontier LLMs; open coding models from Qwen, Mistral, DeepSeek |
| **Acting: agents** | LLM + **tool calling** in a harness | Booking, searching, editing files, running commands | Trained to output **structured tool calls** (JSON) and to use the results | Any frontier LLM; see [05 Build an agent](../05_Build-Agent-From-Scratch/README.md), [15 MCP demo](../15_MCP-Demo/README.md) |
| **Running on a phone, PC or board** | **Small language model (SLM)**, 1–30 billion parameters | Offline, private, low-latency AI | **Distillation** from a big model, **quantization** to 4 bits, architectures tuned for phones | Gemma 4 E2B and E4B, small Qwen models, Phi, Mistral small models |
| **Seeing: images, screenshots, documents** | **Vision-language model (VLM)** | Describe images, read charts and PDFs, use a computer screen | An image encoder (often a ViT) whose output is fed into the LLM as extra tokens | Most frontier LLMs; open: Qwen, Gemma 4 |
| **Search and RAG** | **Embedding model** | Turn text (or images) into a vector of numbers, so "similar meaning" = "close vectors" | **Contrastive training**: pull matching pairs together, push others apart | Qwen3-Embedding, EmbeddingGemma, BGE-M3, Gemini Embedding, Voyage |
| **Better search results** | **Reranker** (cross-encoder) | Re-sort the top 50 search hits so the best 5 come first | Reads the query and each document *together*: slower, but much more accurate than vectors alone | Cohere, BGE and Qwen rerankers |
| **Speech to text** | **ASR** model (encoder-decoder or CTC) | Transcription, voice commands, in-car voice | Trained on hundreds of thousands of hours of speech; **streaming** versions output words while you speak | Whisper, NVIDIA Parakeet, Canary and Nemotron Transcribe, Qwen3-ASR |
| **Text to speech** | **TTS** model | Voice assistants, accessibility | Predicts sound tokens, then a vocoder turns them into audio | ElevenLabs, OpenAI and Google TTS, open Kokoro |
| **Real-time voice and video conversation** | **Speech-to-speech / full-duplex** model | Talk and be interrupted naturally | Audio in and audio out directly, without a separate text step, so the delay is low | OpenAI GPT-Live and Realtime, Gemini Live, Meta realtime voice |
| **Finding objects in camera images** | **Object detector** | ADAS, factory inspection, counting | One fast pass over the image (YOLO), or a detection transformer without the clean-up step (RF-DETR) | YOLO family, RF-DETR, Grounding DINO (find any named object) |
| **Exact outlines of objects** | **Segmentation model** | Medical images, robots grasping, photo editing | Outputs a mask for every pixel; "promptable" models segment whatever you point at | SAM 3, Mask R-CNN |
| **Distance from one camera** | **Depth model** | Robots, AR, cheap 3D sensing | Learns 3D shape cues from huge photo collections | Depth Anything |
| **Making images** | **Image generation** (diffusion or autoregressive) | Design, marketing, concept art | Starts from noise and removes it step by step, guided by the text | Google Nano Banana, OpenAI image models, Flux, Stable Diffusion, Meta Muse Image |
| **Making video and music** | Video and music generation | Ads, film pre-visualisation, music | Diffusion over space *and* time, so frames stay consistent | Google Veo, Gemini Omni and Lyria, Meta Muse Video |
| **Predicting the future of a number** | **Time-series foundation model** | Demand, battery state of charge, server load | Pre-trained on millions of time series, so it forecasts a new one with no training | Amazon Chronos, Google TimesFM |
| **Blocking attacks and harmful content** | **Guard model** (small classifier) | Screen prompts for injection and jailbreaks; screen outputs for unsafe content | Small and fast (22M–12B parameters), so it can check every message | Llama Prompt Guard 2 (22M, 86M), Llama Guard 4, ShieldGemma |
| **Security work** | **Cyber-specialist model** | Find and fix vulnerabilities, reverse engineering, SOC work | A general model fine-tuned on security tasks; usually **access-restricted** because of misuse risk | Google's Gemini cyber models (behind CodeMender), OpenAI's cyber models |
| **Medicine, law, finance** | **Domain model** | Specialist vocabulary and tasks | Further training on domain data, plus domain evaluation | Google MedGemma |
| **Simulating a world** | **World model** | Train robots and agents in imagined environments | Predicts the next *state of the world*, not the next word | Google Genie |

## Part 3: Design choices that make a model fit a job

Two models can have the same architecture and still suit very different jobs. The difference is usually one of these **specific implementation choices**. This is the most useful table on the page when you have to pick or build something.

| Design choice | What it is | Why it helps | Use it when | Trade-off |
|---|---|---|---|---|
| **Instruction tuning** | Extra training on (request → good answer) pairs | Turns a text-continuer into an assistant that follows instructions | Always, for anything chat-like | Needs high-quality examples |
| **RLHF / RLAIF / constitutional training** | Reinforcement learning from human (or AI) preferences | Makes answers more helpful and honest, and teaches the model to refuse harmful requests | Public-facing assistants | Can make a model over-cautious |
| **Reasoning (test-time compute)** | The model writes out its thinking before the answer; trained with RL on checkable problems | Much better at maths, code, planning and multi-step tasks | Hard problems, where accuracy matters more than speed | Slower and costs more tokens |
| **Mixture of experts (MoE)** | A router sends each token to a few of many experts | A model can know a lot (large *total* parameters) yet run fast (few *active* parameters) | Large models served cheaply. Example: a "35B-A3B" model has 35 B total and 3 B active per token | Still needs memory for **all** the parameters |
| **Quantization** | Store each number in 8 or 4 bits instead of 16 or 32 | 2–4× smaller and faster; makes edge devices possible | Phones, PCs, boards, cheaper servers. `q4_0` in llama.cpp means 4-bit | A small loss of quality; check with your own tests |
| **Distillation** | A small "student" model is trained to copy a big "teacher" | Much of the big model's skill in a small one | You need a small, fast model for one domain | The student is only as good as the teacher on that domain |
| **Fine-tuning, LoRA, QLoRA** | Adjust a pre-trained model on your data; LoRA trains only small add-on tables | Teaches your format, vocabulary or style for a fraction of the cost | Fixed output formats; domain vocabulary; a consistent tone | Doesn't reliably teach new **facts** (use RAG for those). Every new dataset is a poisoning risk |
| **RAG** (retrieval-augmented generation) | Search your documents, then give the best passages to the model with the question | Answers from **your current, private data**, with sources | Company documents, manuals, anything that changes | Retrieval quality limits answer quality; retrieved text can carry prompt injection |
| **Long context** (RoPE scaling, grouped-query attention, sliding windows, KV cache) | Ways to let the model read 200 K – 1 M+ tokens | Read whole codebases, contracts or logs at once | Large inputs that don't split well | Cost and delay grow with length; details in the middle can be missed |
| **Tool calling and structured output** | Trained to emit JSON tool calls; **constrained decoding** forces valid JSON | Reliable agents and integrations | Any agent; any output a program must parse | Each tool is a new attack surface (see [50 Attacks](../50_AI_Architecture/02_Attacks-and-Checklist.md)) |
| **Multimodal encoders** | An image or audio encoder feeds tokens into the LLM | One model for text, images and sound | Screenshots, documents, camera frames | Images can carry hidden instructions |
| **Contrastive training** (CLIP style) | Pull matching pairs (image + caption, question + answer) together in vector space | Produces embeddings where "close" means "similar meaning" | Embedding models, image search, zero-shot classification | Needs many good pairs |
| **Matryoshka embeddings** | The first 64, 128, 256… numbers of a vector are each useful on their own | Shorten vectors to save storage, with little loss | Large vector databases; edge search | Slightly lower accuracy at short lengths |
| **Speculative decoding** | A small model guesses several tokens; the big model checks them in one go | 2–3× faster generation with identical output | Serving chat at scale | Needs a good draft model |
| **Streaming and full-duplex audio** | Process audio in small chunks while still listening | Natural, interruptible voice conversation | Voice assistants, in-car voice | Harder to evaluate; more moving parts |
| **NMS-free detection** (DETR family) | The detector outputs final boxes directly, without a clean-up step | Simpler, more predictable timing | Real-time vision with a fixed time budget | Transformers can be heavier than small CNN detectors |
| **Safety classifiers around the model** | Separate guard models check inputs and outputs | Blocks known attacks without changing the main model | Every public-facing or agentic system | Known-pattern detectors miss new attacks; they're one layer, not the defence |
| **Open weights vs API** | Download the model, or call it over the internet | Open: privacy, offline use, full control. API: strongest models, no hardware | Open for sensitive data, air-gapped labs, edge; API for peak capability | Open: you run and secure it yourself. API: data leaves your network |

**A common mistake:** fine-tuning to teach facts. Fine-tuning changes *behaviour* (format, style, vocabulary). For *facts* that change, use RAG. For *skills* the model lacks, use a bigger or reasoning model first.

## Part 4: The landscape in December 2026

> [!NOTE]
> Checked on **22 December 2026** against official pages where they exist. Names and version numbers change every few weeks: use the links for the current list. Leaderboards disagree with each other, so this page lists families, not rankings.

### Proprietary frontier models (used through an API or an app)

| Company | Family and tiers | What the tiers are for | Official page |
|---|---|---|---|
| **Anthropic** | Claude **Fable 5.2**; **Opus 5.6**; **Sonnet 5.6**; Haiku | Fable: the most capable, for demanding reasoning and agents that run for hours. Opus: Anthropic's recommended starting point for most work. Sonnet and Haiku: faster and cheaper. (Claude Mythos is a limited-access tier for selected security partners.) | [Models overview](https://platform.claude.com/docs/en/models/overview) |
| **OpenAI** | GPT-6.x **Astra** and **Sol**; earlier tiers Terra and Luna; GPT-Live for voice and video | Astra: frontier reasoning, coding and professional work. Sol and Terra: balance of capability and cost. Luna: high volume. Healthcare and cyber configurations exist | [Model release notes](https://help.openai.com/en/articles/9624314-model-release-notes) |
| **Google** | **Gemini 4** family; Gemini Flash and Flash-Lite; Nano Banana (images); Veo (video); Lyria (music); Genie (world model) | Pro-class tiers for hard tasks; Flash tiers for speed and agents; Flash-Lite for high volume | [Model cards](https://deepmind.google/models/model-cards/), [API changelog](https://ai.google.dev/gemini-api/docs/changelog) |
| **Meta** | **Muse** family (Spark, Glimmer, Image, Video, Voice) and Llama 4 | Some Muse models are API-only; Glimmer and Llama 4 have open weights | [Meta AI developers](https://developer.meta.com/ai/llama-protections/) |
| **xAI** | Grok | General assistant | – |

### Open-weight models (download and run yourself)

| Family | Maker | Strength | Licence (check each model) |
|---|---|---|---|
| **Qwen** (Qwen 4, Qwen3.8) | Alibaba | The most downloaded open family; many sizes, including small MoE models such as 35B-A3B that run on one PC | Mostly Apache 2.0 |
| **DeepSeek** (V4, V4.1-Flash) | DeepSeek | Strong reasoning and coding at low cost; very large MoE | MIT |
| **Kimi** (K3.1) | Moonshot AI | Among the strongest open models | Check per model |
| **GLM** (GLM-5.x) | Z.ai (Zhipu) | Strong coding and agents; long context | Check per model |
| **Gemma 4** | Google | **Best for edge**: E2B and E4B run on phones and boards, multimodal, 140+ languages | Apache 2.0 |
| **Llama 4, Muse Glimmer** | Meta | Western default; long context | Llama licence / Apache 2.0 (Glimmer) |
| **Mistral** (Large, Small, 5 previews) | Mistral AI (France) | European option; good small models | Mostly Apache 2.0 |
| **gpt-oss** (20b, 120b) | OpenAI | OpenAI's open-weight reasoning models | Apache 2.0 |
| **Ergo** | Amazon | Amazon's first open-weight LLM (Dec 2026) | Check |

**Specialist open models:** embeddings (Qwen3-Embedding, EmbeddingGemma, BGE-M3), speech (Whisper, Parakeet, Canary, Qwen3-ASR), vision (YOLO, RF-DETR, SAM 3, Depth Anything), guards (Llama Prompt Guard 2, Llama Guard 4), time series (Chronos). Leaderboards to check: [MTEB](https://huggingface.co/spaces/mteb/leaderboard) for embeddings, [Open ASR](https://huggingface.co/spaces/hf-audio/open_asr_leaderboard) for speech.

**Trends to notice:**
- **Specialist models are back.** The labs now release models for one job (cyber, medicine, voice, forecasting) next to the general ones.
- **MoE everywhere.** Most new large open models are MoE, written as "total B / active B".
- **Tiers within a family.** Every vendor sells a capable-and-slow tier and a cheap-and-fast tier. Agents often combine them: a big model plans, small ones do the routine steps.
- **Open models trail closed ones by a few months**, and they are now good enough for many private, self-hosted uses.

## Part 5: How to choose a model

```mermaid
flowchart TD
    S([New AI task]) --> Q1{Is the data text,<br/>or another kind?}
    Q1 -->|table of numbers| ML[Classic ML first:<br/>gradient boosting or a small MLP]
    Q1 -->|normal data only,<br/>find the odd ones| AE[Autoencoder or<br/>anomaly detector]
    Q1 -->|images| V{Find, outline<br/>or describe?}
    V -->|find or outline| DET[Detector or segmenter:<br/>YOLO, RF-DETR, SAM]
    V -->|describe or read| VLM[Vision-language model]
    Q1 -->|speech| ASR[Speech-to-text model]
    Q1 -->|text| Q2{Must the data stay<br/>on your network or device?}
    Q2 -->|yes| Q3{How much hardware?}
    Q3 -->|phone, board, laptop| SLM[Small model, 4-bit:<br/>Gemma 4 E2B/E4B, small Qwen]
    Q3 -->|server with GPUs| OPEN[Open-weight model:<br/>Qwen, DeepSeek, Llama, Mistral]
    Q2 -->|no| Q4{How hard is the task?}
    Q4 -->|routine, high volume| CHEAP[Fast, cheap API tier]
    Q4 -->|hard, many steps| BIG[Frontier or reasoning tier]
    SLM --> Q5{Does it need your<br/>own documents?}
    OPEN --> Q5
    CHEAP --> Q5
    BIG --> Q5
    Q5 -->|yes| RAG[Add RAG:<br/>embedding model + reranker]
    Q5 -->|no| Q6{Does it need to<br/>take actions?}
    RAG --> Q6
    Q6 -->|yes| AG[Agent: tool calling +<br/>guard models + human approval]
    Q6 -->|no| DONE([Evaluate on YOUR data])
    AG --> DONE
```

**The checklist behind the diagram:**

1. **Start with the simplest thing that could work.** A gradient-boosted tree beats an LLM on tabular data, at a thousandth of the cost.
2. **Data sensitivity decides open vs API** before quality does. Customer, vehicle or NDA data that can't leave your network means an open-weight model running on your own hardware.
3. **Hardware decides the size.** Rough memory needed at 4-bit: about **0.6 GB per billion parameters**, plus room for the context. A 4 B model fits in about 3 GB; a 27 B model needs about 18 GB.
4. **Latency decides the tier.** Voice and control loops need answers in milliseconds to about one second: small models, streaming, edge.
5. **Check the licence.** Apache 2.0 and MIT allow commercial use. Some "open" licences restrict use, scale or field of use.
6. **Evaluate on your own data.** Leaderboards measure *someone else's* task. Build 20–50 test cases from your real job, and re-run them whenever you change the model (see the [experiments worksheets](../04_Build-LLM-From-Scratch/EXPERIMENTS.md)).
7. **Plan for change.** Put the model name in configuration, not in code. Models are retired within months.

## Part 6: Models in cars and embedded devices

| Use in a vehicle or device | Kind of model | What makes it fit | Practical notes |
|---|---|---|---|
| **ADAS perception** (lanes, cars, pedestrians) | CNN and transformer detectors and segmenters | Fixed, predictable time per frame on the NPU | Quantized to INT8; safety arguments under ISO 26262 and ISO/PAS 8800 (safety of AI in road vehicles) |
| **Driver monitoring** | Small CNNs for face, eyes and gaze | Tiny, runs continuously on low power | Privacy: process on the device and keep no images |
| **In-cabin voice assistant** | Streaming ASR + small LLM + TTS, or an on-device speech-to-speech model | Works without network coverage; low delay | Cloud fallback for hard questions; guard against prompt injection *by voice* |
| **CAN-bus and network intrusion detection** | Autoencoder, gradient boosting, small MLP or a tiny transformer | Learns "normal" traffic; flags anything else in microseconds | See [12 Tiny LLM agent](../12_Tiny_LLM_Agent/README.md) and [13 Backprop detection MAS](../13_Backprop_Detection_MAS/README.md) in this repo |
| **Predictive maintenance, battery health** | Time-series models; gradient boosting on features | Forecasts from sensor history | Runs in the backend or on the gateway |
| **Owner's manual and service assistant** | Small LLM + RAG over the manual | Answers from the real manual, with page references | The manual is the only source; refuse when it isn't covered |
| **Workshop and SOC tools** | Frontier or cyber-specialist LLM through an API | Analysing logs, reverse engineering, writing reports | Never send NDA material or real keys to an external API |

**Running a model on an edge SoC:** the usual path is a small open model → quantize (INT8 or 4-bit) → compile for the NPU → measure speed and accuracy on the real board. For Qualcomm devices, [Qualcomm AI Hub](https://aihub.qualcomm.com/models/gemma_4_e2b_it) publishes pre-compiled models (Gemma 4 E2B among them), with a list of supported chipsets for each model. Check whether your exact chipset is on that list before you plan around a model. Google's [LiteRT-LM and AI Edge Gallery](https://developers.googleblog.com/en/bring-state-of-the-art-agentic-skills-to-the-edge-with-gemma-4/) and llama.cpp are the other common routes.

## Part 7: Security: what to check for each kind of model

The full list of attacks and checks is in [50 Attacks and what to check](../50_AI_Architecture/02_Attacks-and-Checklist.md). By model kind:

| Model kind | Main risks | What to check |
|---|---|---|
| **Any downloaded model** | **Supply chain**: malicious code in pickle files; backdoored weights; fake copies of popular models | Use `safetensors` or GGUF, not pickle. Download from the official organisation, pin the version and hash, keep a model bill of materials (AI-BOM) |
| **LLMs and agents** | Prompt injection (direct and through documents, web pages, images, tool results); data leakage; excessive agency | Guard models on input *and* output; least-privilege tools; human approval for writes; log every tool call |
| **RAG and embeddings** | Poisoned documents in the index; injected instructions in retrieved text; data from one user leaking to another | Control who can add documents; per-user access filters at retrieval time; treat retrieved text as untrusted data |
| **Fine-tuned models** | Poisoned training data plants a backdoor; the model memorises secrets | Check the data's origin; scan for secrets before training; test with trigger phrases |
| **Vision models** | Adversarial patches and stickers; physical attacks on signs | Robustness tests; sensor fusion; plausibility checks |
| **Speech models** | Hidden or ultrasonic commands; voice cloning used for fraud | Confirm risky actions on a second channel; liveness checks |
| **Guard models** | Attacks they weren't trained on get through; adversarial tokenisation | Use them as **one layer**; red-team regularly; combine with permission controls |
| **Edge models** | Model extraction from the device; tampered model files | Encrypt and sign model files; verify the signature at boot (secure boot covers the model too); keep the model in a TEE where possible |
| **Any model used through an API** | Your data leaves your network; the vendor changes or retires the model | Data classification before use; contracts and data residency; pin model versions; keep a fallback |

## Glossary

| Word | Meaning |
|---|---|
| **Parameter** | One number the model learned. "7B" = 7 billion parameters. ([Explained with the 56 parameters of the 2-sentence model](../02_BasicAIModel/PARAMETERS.md).) |
| **Total vs active parameters** | In an MoE model: all experts vs the ones used for one token. "35B-A3B" = 35 B total, 3 B active |
| **Token** | A piece of text, about ¾ of an English word |
| **Context window** | How many tokens the model can read at once |
| **Open weights** | You can download the parameters. Not the same as open source: the training data and code are usually not public |
| **Foundation model** | A large model pre-trained on broad data, then adapted to many jobs |
| **Frontier model** | One of the most capable models available at the time |
| **SLM** | Small language model, usually under about 30 B parameters, built to run locally |
| **VLM** | Vision-language model: reads images and text |
| **Embedding** | A list of numbers that represents meaning; similar meaning = nearby numbers |
| **Quantization** | Storing parameters with fewer bits (8, 4) to save memory and time |
| **Distillation** | Training a small model to copy a large one |
| **LoRA** | A cheap fine-tuning method that trains small add-on tables instead of the whole model |
| **RAG** | Retrieval-augmented generation: look things up, then answer |
| **RLHF** | Reinforcement learning from human feedback: training on which answers people prefer |
| **Inference** | Using a trained model to produce an output |
| **Hallucination** | A confident answer that isn't true |

## Where to go next

| You want to… | Go to |
|---|---|
| See a model learn, number by number | [02 Basic AI model](../02_BasicAIModel/README.md) and [its parameters](../02_BasicAIModel/PARAMETERS.md) |
| Build a real small LLM | [04 Build an LLM from scratch](../04_Build-LLM-From-Scratch/README.md) |
| Turn an LLM into an agent | [05 Build an agent](../05_Build-Agent-From-Scratch/README.md), [15 MCP demo](../15_MCP-Demo/README.md) |
| Design a whole AI system | [50 AI architecture](../50_AI_Architecture/README.md) and [concepts and design](../50_AI_Architecture/01_Concepts-and-Design.md) |
| Secure it | [50 Attacks and what to check](../50_AI_Architecture/02_Attacks-and-Checklist.md) |
| Keep up with new models | [AI trends (newsletters)](../AI-Trends.md) |

[← Back to AI agents](../README.md)
