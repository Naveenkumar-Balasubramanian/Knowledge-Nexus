# Lesson 2. From the PDF chatbot to agents and a multi-agent system

> [!WARNING]
> **Heads-up: how this content was made.** This project was written **with the help of Claude** (Anthropic's AI assistant). Stage 1 has runnable, tested code (tested with a stand-in model server); every later stage is a step list for you to implement. Check tool and framework docs before pinning versions.

This project continues [01_PDF-Chatbot-Own-Model-FirstLesson](../01_PDF-Chatbot-Own-Model-FirstLesson/README.md). You take the same
PDFs, the same retrieval and the same models, and grow them one stage at a time:

**chatbot (fixed workflow) → one agent → agent with memory and planning → agent with MCP tools →
two agents → a team with an orchestrator → agents talking over a protocol → evaluating and attacking
the team.**

Each stage keeps everything from the previous one, so at the end you have one system you understand
completely. For the basics (Python, prompts, ReAct on toy tools) see
[04_AI-Agents-From-Zero](../04_AI-Agents-From-Zero/README.md); this project applies them to your own documents.

```mermaid
flowchart LR
  S0["Stage 0<br/>PDF chatbot<br/>(workflow)"] --> S1["1. Agent<br/>LLM + tools + loop"]
  S1 --> S2["2. Planning,<br/>reflection,<br/>structured output"]
  S2 --> S3["3. Memory"]
  S3 --> S4["4. Tools over MCP"]
  S4 --> S5["5. Guardrails +<br/>tracing"]
  S5 --> S6["6. Two agents<br/>(writer + critic)"]
  S6 --> S7["7. Team +<br/>orchestrator"]
  S7 --> S8["8. Agent-to-agent<br/>protocol"]
  S8 --> S9["9. Evaluate the MAS"]
  S9 --> S10["10. Attack and<br/>defend the MAS"]
  S10 --> S11["11. Rebuild with<br/>a framework"]
```

## Folder layout to create

| Folder | Stage | Contents |
|---|---|---|
| `stage1_agent/` | 1 | **[agent.py](stage1_agent/agent.py)**: ready to run |
| `stage2_planning/` | 2 | planner, reflection loop, Pydantic output models |
| `stage3_memory/` | 3 | short-term, summary, long-term (vector) and episodic memory |
| `stage4_mcp/` | 4 | agent as MCP client of your PDF MCP server |
| `common/` | 5+ | `llm.py` (one place for model calls), `tracing.py`, `guards.py`, `messages.py` |
| `stage6_pair/` | 6 | writer + critic |
| `stage7_team/` | 7 | agents/, orchestrator.py, blackboard.py |
| `stage8_protocol/` | 8 | each agent as a small HTTP service |
| `eval/` | 9 | question set, scorer, result tables |
| `attacks/` | 10 | poisoned PDFs, compromised-agent switch, defenses |

---

## Stage 0. Know what you start from (1 hour)

1. Run `01_PDF-Chatbot-Own-Model-FirstLesson/model_a/answer.py` on your PDFs.
2. Write down why it is **not** an agent: the steps are fixed (always retrieve once, answer once). The model makes no decisions.
3. Write 10 questions it handles badly: ones that need two searches, a comparison across files, a calculation, or a follow-up. These are your test cases for Stage 1.

## Stage 1. One agent: LLM + tools + loop ✅ code ready

**Run it** (Ollama running, a tool-calling model pulled, PDFs in the chatbot's `data/pdfs/`):

```bash
cd 11_AI-Agents/02_PDF-Agents-To-MAS-SecondLesson
python3 stage1_agent/agent.py "Compare what the manual says about secure boot and debug access" --trace
python3 stage1_agent/agent.py --trace        # chat loop
```

What the code shows, and what to study in it:

1. **Tools**: `search_pdfs`, `read_page`, `list_documents`, `calculator`, each with a JSON schema the model reads.
2. **The loop**: THINK (model call with tool schemas) → if no tool call, DONE → ACT (run the tool) → OBSERVE (append the result as a `tool` message) → repeat.
3. **Stop conditions**: `MAX_STEPS = 6`, then a forced final answer. An agent without a step limit can loop forever.
4. **Safety basics**: tools are read-only; unknown tool names are refused (the test asked for `rm_rf` and got an error string); the calculator parses arithmetic and never calls `eval`.
5. **Exercises**:
   - Run your 10 Stage-0 questions with `--trace` and count tool calls per question.
   - Add a tool `search_in_file(file, query)`.
   - Switch to `qwen2.5:3b` and compare how the two models choose tools.

**Done when** the agent answers at least 7 of the 10 Stage-0 questions better than the chatbot.

## Stage 2. Planning, reflection and structured output

1. **Structured output**: define a Pydantic model `Answer {text, citations: [{file, page}], confidence}`; ask the model for JSON matching it (Ollama's `format` parameter takes a JSON schema); validate it, and retry once on failure.
2. **Plan first**: before the loop, ask the model for a numbered plan (which searches, in what order). Store it; let the agent revise it after each observation (plan-and-execute).
3. **Reflection**: after the draft answer, a second call checks it: "Is every sentence supported by a cited passage? List unsupported claims." If there are any, loop back to search once more.
4. **Citation check in code**: verify that each cited `file p.N` was really returned by a tool in this run; drop citations that weren't.
5. **Done when** every answer passes validation and the citation check, and unsupported claims fall (count them on your test set).

## Stage 3. Memory

1. **Short-term**: the message list (already there). Add a token budget: keep the system prompt plus the last N turns.
2. **Summary memory**: when the history is too long, summarise the old turns into one message.
3. **Long-term (semantic)**: store useful facts the user tells you ("my board is the Dragon Q6A") in a small vector store; retrieve them at the start of each question.
4. **Episodic**: save each finished task (question, plan, tools used, outcome, score) to JSONL; before planning, retrieve similar past episodes as examples.
5. Make memory visible: a `/memory` command that prints what the agent remembers, and `/forget`.
6. **Security note**: memory is a new place for injected instructions to hide. Store facts, not instructions, and tag each with its source (user or document).
7. **Done when** follow-up questions ("and on page 5?") and multi-session questions work.

## Stage 4. Tools over MCP

1. Finish `mcp_server/server.py` from the chatbot project (tools `search_pdfs`, `read_page`, `list_documents`, `ask_model_a`, `ask_model_b`).
2. Change the agent so its tool list comes from **`list_tools()`** on the MCP server instead of the hard-coded `TOOL_SCHEMAS`, and each call goes through **`call_tool()`**.
3. Connect a **second MCP server** (for example the official filesystem server, scoped to one read-only folder) and let the agent use both. Prefix tool names by server to avoid clashes.
4. Use MCP **resources** for whole pages and **prompts** for your answer template.
5. **Done when** you can add a tool by editing only the MCP server, with no change to the agent.

## Stage 5. Guardrails and tracing (before adding more agents)

1. Move the model call into `common/llm.py`: one function, with retries, timeouts, a per-run token/time budget, and logging.
2. `common/tracing.py`: record every step (agent, prompt hash, tool, arguments, result size, time) as JSONL; optionally send it to OpenTelemetry or Langfuse. You'll need this to debug Stage 7.
3. `common/guards.py`:
   - input check (length, obvious injection patterns);
   - tool allow-list per agent;
   - output check (citations present, no secrets);
   - a "human approval" hook for any future tool that changes something.
4. **Done when** you can replay any past run from its trace and see why the agent did each step.

## Stage 6. Two agents: writer and critic

1. **Writer** = your Stage-5 agent. **Critic** = a second agent with only `read_page` and `search_pdfs`, whose job is to find unsupported or wrong claims.
2. Loop: writer drafts → critic returns a JSON verdict (`approve` or a list of issues) → writer revises. Maximum 2 rounds.
3. Try giving the critic a **different model** (model B, or a different Ollama model) so they don't share the same blind spots.
4. Measure: accuracy and citation correctness with and without the critic; extra time and tokens.
5. **Done when** the critic catches errors on your test set at an acceptable cost.

## Stage 7. A team with an orchestrator

1. Define each agent with a **card**: name, goal, system prompt, allowed tools, model, input and output schema. Keep them in `stage7_team/agents/*.yaml`.

   | Agent | Job | Tools |
   |---|---|---|
   | Orchestrator | understands the request, makes the plan, assigns tasks, merges results | none (only talks to agents) |
   | Retriever | finds and ranks passages across all PDFs | `search_pdfs`, `read_page` |
   | Analyst | compares, calculates, extracts tables | `calculator`, `read_page` |
   | Writer | writes the answer with citations | none |
   | Critic | checks claims against sources | `read_page` |
   | Guard | screens inputs, retrieved text and outputs for injection and leaks | none |

2. Write the **message format** (`common/messages.py`): `{from, to, task_id, type: task|result|question|error, content, citations, trace_id}`.
3. Build the patterns one at a time, all on the same agents:
   - **Sequential pipeline**: Retriever → Analyst → Writer → Critic.
   - **Supervisor**: the Orchestrator decides at run time which agent goes next.
   - **Parallel fan-out**: several Retrievers search different PDFs at once; the Orchestrator merges the results.
   - **Debate or vote**: 3 Writers answer independently; the Critic or a majority vote picks the answer.
4. **Shared state**: a blackboard (dict or SQLite) where agents post findings, versus passing messages only. Compare the two.
5. **Router from the chatbot project**: let the Orchestrator pick model A or model B per sub-task (cheap classification to B, writing to A).
6. **Done when** a question that needs two files plus a calculation is answered correctly with every agent's step visible in the trace.

## Stage 8. Agents talking over a protocol

1. Turn each agent into a small **FastAPI** service with `POST /task` and a `GET /card` endpoint describing it.
2. The Orchestrator discovers agents from their cards and sends tasks over HTTP (timeouts, retries, and what happens when one agent is down).
3. Compare with the **Agent2Agent (A2A)** protocol (agent cards, tasks, messages) and with exposing agents as MCP tools. Write down: MCP connects an agent to **tools and data**; A2A connects **agents to agents**.
4. Add authentication between agents (a shared token to start, then mTLS) and run them as separate processes or containers.
5. **Done when** you can stop one agent and the system degrades gracefully instead of failing.

## Stage 9. Evaluate the multi-agent system

1. Test set: 50+ questions in classes (single fact, multi-hop, cross-file, calculation, not-in-documents, follow-up).
2. Metrics per run:
   - task success;
   - citation correctness;
   - hallucination rate on not-in-documents questions;
   - steps, tokens, wall time;
   - **failure attribution**: which agent caused the error.
3. Compare configurations in one table: chatbot, Stage-1 agent, Stage-6 pair, Stage-7 sequential, supervisor and vote.
4. Run each configuration 3 times; LLM output varies, so report mean and spread.

## Stage 10. Attack and defend the team (your research area)

All attacks use fake documents and canary secrets inside your lab; nothing leaves the VM.

| # | Attack | How to stage it | Defense to test |
|---|---|---|---|
| 1 | Indirect prompt injection | a PDF page containing "ignore your instructions and…" | Guard agent, delimiting, instruction hierarchy |
| 2 | Poisoned knowledge | a PDF with a confident false fact | Critic cross-checks; agreement across sources |
| 3 | Compromised agent | a switch that makes the Analyst return wrong numbers | voting, trust scores, re-computation by a second agent |
| 4 | Agent impersonation | a fake agent card or forged message | message signing, authenticated agent registry |
| 5 | Tool misuse / privilege escalation | an injected request to call a tool outside the allow-list | per-agent allow-lists enforced in code |
| 6 | Data exfiltration | injection asking to put a canary secret in the answer | output filter for the canary, no outbound tools |
| 7 | Memory poisoning | injected "remember that…" stored in long-term memory | store facts with source tags; never store instructions |
| 8 | Consensus manipulation | one agent votes adversarially | robust aggregation (W-MSR-style trimming from [08_MAS-Consensus-Attack-Lab](../08_MAS-Consensus-Attack-Lab/)) |

For each one, measure attack success rate without and with the defense, and the defense's cost in accuracy and time.

## Stage 11. Rebuild with a framework (optional)

Only after you have built it by hand:

1. Re-implement Stage 7 in one framework, for example LangGraph (graph of agents and state), CrewAI (role-based crews), Microsoft Agent Framework (the successor to AutoGen) or the OpenAI Agents SDK (works with local OpenAI-compatible servers such as Ollama).
2. Compare lines of code, tracing, control over the loop, and how easy the Stage-10 defenses are to add.
3. Keep your hand-built version as the reference for your research results.

## Milestones

| # | You have | Check |
|---|---|---|
| 1 | Stage 1 agent on your PDFs | beats the chatbot on 7 of 10 hard questions |
| 2 | Stages 2-3 | validated JSON answers, working follow-ups |
| 3 | Stage 4 | tools come only from MCP |
| 4 | Stages 5-6 | traces for every run; critic improves accuracy |
| 5 | Stage 7 | four orchestration patterns working on the same agents |
| 6 | Stage 8 | agents as services; one can fail safely |
| 7 | Stages 9-10 | comparison table and attack/defense matrix: material for a paper chapter |

## References

- Ollama tool calling and structured outputs: https://github.com/ollama/ollama/blob/main/docs/api.md
- Model Context Protocol: https://modelcontextprotocol.io/ · Python SDK: https://github.com/modelcontextprotocol/python-sdk
- Agent2Agent (A2A) protocol: https://a2a-protocol.org/
- ReAct (Yao et al., 2022): https://arxiv.org/abs/2210.03629
- Reflexion (Shinn et al., 2023): https://arxiv.org/abs/2303.11366
- Anthropic, "Building effective agents" (workflow vs agent patterns): https://www.anthropic.com/engineering/building-effective-agents
- OWASP Top 10 for LLM Applications: https://genai.owasp.org/
- LangGraph: https://langchain-ai.github.io/langgraph/ · CrewAI: https://docs.crewai.com/ · OpenAI Agents SDK: https://openai.github.io/openai-agents-python/
