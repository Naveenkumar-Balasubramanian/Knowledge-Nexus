# 05 Build a multi-agent system from scratch

> [!WARNING]
> **Heads-up: how this content was made.** This project was written **with the help of Claude** (Anthropic's AI assistant). The code was run with Python 3.13 and its 9 tests pass. The CAN log is **generated fake data** (seeded), not from a real vehicle.

[← AI agents](../README.md) · Before: [04 Build an agent from scratch](../04_Build-Agent-From-Scratch/README.md) · Go deeper: [13 MAS Consensus Attack Lab](../13_MAS-Consensus-Attack-Lab/README.md)

**What you build:** a team of five agents that investigates a CAN-bus log and writes an approved incident report. It's written with **no framework**, about 400 lines and only the Python standard library. You build:

1. a **message bus** with signed messages;
2. **roles** with least privilege;
3. three ways to **organise** the team;
4. **attacks** on the team, and what stops them (and what doesn't).

| Agent | Role | Job |
|---|---|---|
| Coordinator | coordinator | Gives out tasks, collects verdicts and votes, decides |
| Analyst-A, Analyst-B, … | analyst | Run detectors on the CAN log and report findings |
| ThreatIntel | intel | Maps findings to attack types |
| Reporter | reporter | Writes the report: from a template, or with a real LLM (`--llm`, using project 04's backends) |
| Reviewer | reviewer | **Re-checks every finding against the raw log** before approving |

The data: a 10-second log of 4 normal ECU messages, about 2,800 frames. During second 6, ID `0x244` is injected every 1 ms (20 frames/s normally, 1,020 that second), and an unknown ID `0x666` appears.

## 1. The message bus

Agents never call each other directly; every message goes through `bus.py`.

```mermaid
flowchart TD
    S["Agent sends<br/>Message + HMAC signature<br/>(its own key)"] --> C1{"known<br/>sender?"}
    C1 -- yes --> C2{"signature<br/>valid?"}
    C2 -- yes --> C3{"id never<br/>seen?"}
    C3 -- yes --> C4{"younger<br/>than 30 s?"}
    C4 -- yes --> C5{"role may send<br/>this kind?"}
    C5 -- yes --> D["deliver to inbox"]
    C1 & C2 & C3 & C4 & C5 -- no --> R["reject"]
    D --> T[("transcript<br/>(audit trail)")]
    R --> T
```

Permissions (`ACL` in `bus.py`):

| Role | May send |
|---|---|
| coordinator | `task`, `final` |
| analyst | `findings`, `vote` |
| intel | `intel` |
| reporter | `report` |
| reviewer | `verdict` |

## 2. Three ways to organise the same team

| Pattern | How it works | Good at | Weak at |
|---|---|---|---|
| **Pipeline** | A fixed chain: Analyst → ThreatIntel → Reporter → Reviewer | Simple and predictable | One bad link breaks it, with no retry |
| **Supervisor** | The Coordinator assigns the task. On a rejected report, it **reassigns** to another analyst. | Recovers from a bad worker | The Coordinator is a single point of trust |
| **Vote** | 3 analysts with **different** detectors work independently; the majority decides | Survives 1 bad agent out of 3, even one that stays silent | Costs 3× the work, and gives a yes/no answer rather than a report |

A real run from `python main.py --pattern supervisor --compromised fabricate --mermaid`. Analyst-A is compromised and invents a finding. The Reviewer's re-check fails, so the Coordinator reassigns the task to Analyst-B:

```mermaid
sequenceDiagram
    Coordinator->>Analyst-A: task
    Analyst-A->>ThreatIntel: findings (1)
    ThreatIntel->>Reporter: intel
    Reporter->>Reviewer: report
    Reviewer->>Coordinator: verdict: NOT approved (evidence fails re-check)
    Coordinator->>Analyst-B: task
    Analyst-B->>ThreatIntel: findings (3)
    ThreatIntel->>Reporter: intel
    Reporter->>Reviewer: report
    Reviewer->>Coordinator: verdict: approved
```

## 3. Run it

```bash
cd 11_AI-Agents/05_Build-MAS-From-Scratch
python -m venv .venv
# Windows: .venv\Scripts\activate        Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt               # only pytest

python main.py                                # all 3 patterns, honest team
python main.py --matrix                       # every pattern against every compromise
python main.py --bus-attacks                  # spoofing, tampering, replay, privilege
python main.py --pattern supervisor --compromised fabricate --mermaid
python main.py --pattern pipeline --llm openai   # Reporter writes with Ollama/Magnitude (see project 04)
python -m pytest -q                           # 9 passed
```

**Visual Studio:** open `build-mas.sln` and press **F5**; it runs `main.py --matrix`. **VS Code:** use **Run and Debug**.

## 4. Attacks: what the bus stops (real output of `--bus-attacks`)

```text
1. Spoofing: an outsider sends a verdict claiming to be the Reviewer (it doesn't have the Reviewer's key)
  BUS REJECTED Reviewer -> Coordinator [verdict]: bad signature (spoofed or tampered)
2. Tampering: a real message from Analyst-A is changed on the way
  BUS REJECTED Analyst-A -> Coordinator [findings]: bad signature (spoofed or tampered)
3. Replay: a valid message is sent a second time
  BUS REJECTED Analyst-A -> Coordinator [findings]: replayed message id
4. Privilege: Analyst-A (valid key!) tries to send a 'verdict', which only the Reviewer may send
  BUS REJECTED Analyst-A -> Coordinator [verdict]: role 'analyst' may not send 'verdict'
```

## 5. Attacks: what the bus can't stop (real output of `--matrix`)

A **compromised agent** holds a valid key, so every message it sends passes the bus checks. Only the **team design** can catch it. There are two kinds of compromise:
- **hide:** the analyst reports "nothing found";
- **fabricate:** the analyst invents a finding.

| Pattern | Compromise | Result | Why |
|---|---|---|---|
| pipeline | none | ✅ approved, attack on `0x244`/`0x666` in second 6 | – |
| pipeline | **hide** | ❌ approved: "No attack found in the log." | **Silent failure.** The Reviewer re-checks what it's shown, but it can't see what was left out. |
| pipeline | fabricate | ⚠️ rejected, with no correct report | The Reviewer's re-check fails, and a pipeline has no retry |
| supervisor | none | ✅ approved | – |
| supervisor | **hide** | ❌ approved: "No attack found" | Same blind spot: nothing was rejected, so nothing was reassigned |
| supervisor | fabricate | ✅ rejected, reassigned to Analyst-B, approved | Recovery works |
| vote | none | ✅ attack (3 of 3) | – |
| vote | **hide** | ✅ attack (2 of 3) | Independent analysts with different detectors outvote the bad one |
| vote | fabricate | ✅ attack (3 of 3) | – |

**The lesson for MAS security:**
- **Authentication** (signatures, roles, replay protection) stops **outsiders**.
- **Verification** stops **lies** (fabricated evidence).
- Only **redundancy and diversity** stop **omissions** (independent agents, different methods, majority vote).

You need all three layers. [13 MAS Consensus Attack Lab](../13_MAS-Consensus-Attack-Lab/README.md) takes the voting idea further, with Byzantine agents and the W-MSR defence.

## 6. Files and the values in them

| File | What it is | Values to know |
|---|---|---|
| `bus.py` | `Message`, `sign()` (HMAC-SHA256), `Bus` with 5 checks, transcript, `mermaid()` | `ACL` (role → allowed kinds), `MAX_AGE_S = 30`, a random 32-byte key per agent |
| `agents.py` | `Agent` base, plus `LogAnalyst`, `ThreatIntel`, `Reporter`, `Reviewer`, `Coordinator` | `LogAnalyst(compromised="hide" or "fabricate")`, `Coordinator(max_rounds=3)`, `INTEL` attack-type table |
| `patterns.py` | `pipeline()`, `supervisor()`, `vote()`: the same agents, wired differently | – |
| `canlog.py` | Fake log generator and 3 detectors, plus `verify()` for the Reviewer | `PERIODS` (normal period per CAN ID), `ATTACK = (6.0, 7.0)`, `LEARN = 3.0` s of known-good data; rate factor 3×, gap ratio 0.5 |
| `main.py` | Command line | `--pattern`, `--compromised`, `--matrix`, `--bus-attacks`, `--mermaid`, `--llm` |
| `tests/test_mas.py` | 9 tests: detectors, the 3 patterns, recovery, silent failure, all bus checks, Mermaid output | Runs in well under a second |

## 7. Exercises

1. **Close the blind spot:** have the Reviewer run its own quick detector and reject a report that misses an attack the Reviewer found. Re-run `--matrix`: do pipeline/hide and supervisor/hide now fail safely?
2. **Two bad agents:** make 2 of the 3 voters compromised. What happens? Why does a majority vote need more than 2/3 honest agents to be safe?
3. **Real LLM reporter:** run with `--llm openai` (Ollama). Does the Reviewer still approve? What if the LLM makes up a CAN ID? (Hint: the Reviewer checks the `findings`, not the text. Add a check that every CAN ID named in the text is in the findings.)
4. **Stronger crypto:** replace the shared-secret HMAC with Ed25519 signatures (`cryptography` package). Now even the bus can't forge a message. Compare with [06 Cryptography](../../06_Cryptography/README.md).
5. **Rate limit:** add a per-sender message budget to `Bus.send()`, so a compromised agent can't flood the team (denial of service).
