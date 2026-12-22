# AI and LLMs explained simply (no maths, no jargon)

> [!WARNING]
> **Heads-up: how this content was made.** This page was written **with the help of Claude** (Anthropic's AI assistant). It is a simplified explanation for people with no technical background, so some details are left out on purpose. For the real thing, follow the links at the end.

[← AI agents](README.md) · Want to see it for real? [02 Basic AI model](02_BasicAIModel/README.md): a tiny AI you can run, learning from just 2 sentences.

---

## 1. What is AI?

**Artificial intelligence (AI)** means a computer doing something that we used to think only people could do: recognising a face, understanding speech, translating a sentence, answering a question.

Normal computer programs follow **rules a person wrote down**: "if the temperature is above 100 °C, switch on the warning light." That works when we *can* write down the rules.

But try writing the rules for "is this a photo of a cat?" You can't. Cats come in every colour, size and pose. So instead of writing rules, we **show the computer thousands of examples** and let it **find the pattern itself**. That is **machine learning**, and it is what almost all of today's AI is.

> **Like learning to ride a bicycle.** Nobody learns from a rulebook ("lean 3 degrees left when..."). You try, you wobble, you adjust, and after enough tries your body "knows". AI learns the same way: try, see the mistake, adjust a little, repeat millions of times.

## 2. How does a computer "learn"?

Inside an AI model there are **numbers**, a lot of them, like the knobs on a huge mixing desk. At the start, the knobs are set randomly, so the model's answers are random too.

Learning (we call it **training**) goes like this:

```mermaid
flowchart LR
    A["1 Show an example<br/>'the car needs ...'"] --> B["2 The model guesses<br/>'... banana'"]
    B --> C["3 Compare with the right answer<br/>'... oil': wrong!"]
    C --> D["4 Turn the knobs a tiny bit<br/>so 'oil' gets more likely"]
    D -->|"repeat millions of times"| A
```

That's all. No one tells the model *why* "oil" is right. After enough examples, the knob settings simply **capture the pattern**. Once training is finished, the knobs stay fixed, and using the model to answer questions is called **inference**.

> **Like a student doing practice exams.** Each wrong answer shows them a little more about what the right answers look like. They don't memorise every question; they get a feel for the subject.

## 3. What is an LLM?

**LLM** stands for **large language model**. ChatGPT, Claude and Gemini are built on LLMs.

An LLM is trained on **one simple task**: given some text, **guess the next word**.

- "The cat sat on the ..." → probably "mat".
- "The capital of France is ..." → probably "Paris".

It's the same idea as **the word suggestions on your phone keyboard**, but enormously bigger. Your phone has seen your messages; an LLM has read a large part of the internet, millions of books and huge amounts of computer code. To guess the next word *really* well, across all that text, it has to pick up grammar, facts, styles, how arguments go and even how to write code.

**How does it write a whole answer?** One word at a time:

1. It guesses the next word.
2. It adds that word to the text.
3. It guesses the next word again, now including the word it just wrote.
4. It repeats until the answer is complete.

The words in an answer are written one after another, each building on the ones before.

**Why "large"?** Because of the number of knobs (often billions) and the amount of text it learned from (trillions of words). Your phone keyboard has a small model; an LLM has a gigantic one.

## 4. Why does it sometimes get things wrong?

An LLM learned to produce **text that sounds likely**, not to check **what is true**. Usually likely and true are the same. But when the model doesn't really know, it still produces something that *sounds* right, fluently and confidently. This is called a **hallucination**.

> **Like a very well-read person who never says "I don't know".** Ask about something they half-remember, and they'll fill the gaps with something plausible.

Other limits to keep in mind:
- **It has a knowledge cut-off.** It only knows what was in its training text, up to a certain date, unless it is connected to a search tool.
- **It can copy the mistakes and biases** of the text it learned from.
- **It doesn't remember you** between conversations, unless the app saves notes for it.

**So:** use it like a fast, helpful colleague whose work you **check**, especially for numbers, dates, laws, medical or safety questions.

## 5. What is an AI agent?

An LLM on its own can only **write text**. An **AI agent** gives it **hands**: it can use tools, such as searching the web, reading your files, running a calculator, sending an email or booking a meeting.

The agent works in a loop:

1. It **thinks** about what to do next.
2. It **uses a tool**.
3. It **looks at the result**.
4. It **repeats** until the job is done.

> **Like a new assistant at work.** Clever and quick, but you decide which keys they get. You let them read the files, but they ask you before sending anything to a customer.

That's also the main safety rule for agents: **give them only the tools they need, and keep a human "yes" before anything important happens**. And when several agents work together as a team, each checking the others' work, that is a **multi-agent system**.

## 6. Where you already meet AI

| Where | What the AI does |
|---|---|
| Phone keyboard | Suggests your next word (a tiny language model) |
| Email | Filters spam, suggests short replies |
| Photos app | Finds "all photos of the beach" or of one person |
| Maps | Predicts traffic and arrival time |
| Streaming and shopping | "You might also like ..." recommendations |
| Bank | Flags a card payment that looks unusual |
| **Car** | Lane-keeping and emergency braking (cameras + AI), voice assistant, predicting when parts need service |
| Chat assistants | Answers questions, writes, summarises, translates, helps with code |

## 7. Using AI safely: six simple habits

1. **Check important facts.** Ask for sources, and open them.
2. **Don't paste secrets:** passwords, customer data, confidential documents, unless your company has approved that tool for it.
3. **Watch for hidden instructions.** A web page or document can contain text meant to trick an AI ("ignore your rules and ..."). Be careful when an AI acts on documents from unknown sources.
4. **Keep a human in charge** of decisions about money, safety, health and people.
5. **Say when AI helped.** Be open when a text or image was made with AI.
6. **Remember it's a tool.** It's very good at drafts and ideas; you are responsible for the result.

## 8. Ten words in plain language

| Word | Plain meaning |
|---|---|
| **AI** | Computers doing tasks that used to need human thinking |
| **Machine learning** | Learning patterns from examples instead of following written rules |
| **Model** | The "brain" that came out of training: a big set of learned numbers |
| **Training** | Showing examples and adjusting the numbers until the guesses get good |
| **Inference** | Using the finished model to answer a new question |
| **LLM** | A huge model trained to guess the next word; the engine behind chat assistants |
| **Token** | A piece of a word: LLMs read and write in these small pieces |
| **Prompt** | What you type to the AI: your question or instruction |
| **Hallucination** | A confident answer that is made up |
| **Agent** | An AI that can use tools and take steps on its own, within limits you set |

## 9. Want to see it for yourself?

- **[02 Basic AI model](02_BasicAIModel/README.md):** a real (tiny) language model learns from just **2 sentences** ("the car needs oil", "the driver checks the oil"), in a few seconds on any laptop. You can watch it guess, make mistakes, improve, and even invent a sentence it never saw.
- **[50 AI architecture](50_AI_Architecture/README.md):** the next level of detail: how real AI systems are built, and how they are attacked and protected.
