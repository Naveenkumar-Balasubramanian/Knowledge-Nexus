# PRINCE2: the method, the course, how to prepare, and use cases

> [!WARNING]
> **Heads-up: how this content was made.** This page was written **with the help of Claude** (Anthropic's AI assistant). The exam facts were checked against PeopleCert/AXELOS pages and current exam-prep guides on **25 December 2026**; fees, rules and certificate validity change, so confirm on [peoplecert.org](https://www.peoplecert.org) before you book. PRINCE2® is a registered trademark of PeopleCert group. This page paraphrases the method; it doesn't copy the manual.

[← Project management](../README.md) · Compare: [PMP vs PRINCE2 vs Scrum vs Kanban](../README.md#comparison) · Before: [PMP](../PMP/README.md)

**PRINCE2** (PRojects IN Controlled Environments) is a **method**: it tells you *who decides what, when, and with which documents*. It's strong on **governance**: a project board, stages with go/no-go decisions, and clear tolerances. It's widely used by governments and large organisations, especially in the UK, Europe and Australia. The current version is **PRINCE2 7** (2023). PeopleCert owns it (it acquired AXELOS) and runs the exams.

## The method on one page

PRINCE2 7 has **five integrated elements**:

```mermaid
flowchart TB
    subgraph CTX["Project context: the organisation, the industry, the size and risk of the project"]
        PEOPLE["People<br/>leadership, teams, collaboration, change"]
        PR["7 Principles<br/>(always all of them)"]
        PRA["7 Practices<br/>(aspects managed all the time)"]
        PRO["7 Processes<br/>(who does what, when)"]
    end
    PR --> PRA --> PRO
    PEOPLE -.-> PR
    PEOPLE -.-> PRO
```

### The 7 principles: if one is missing, it isn't a PRINCE2 project

| Principle | What it means in practice |
|---|---|
| **Ensure continued business justification** | The business case is checked at every stage. If the project is no longer worth it, stop it |
| **Learn from experience** | Look for lessons at the start, record them during the project, pass them on at the end |
| **Define roles, responsibilities and relationships** | Everyone knows who decides, who does, who checks |
| **Manage by exception** | Agree tolerances (time, cost, scope, quality, risk, benefits, sustainability). Inside them, the manager decides; outside them, escalate |
| **Manage by stages** | Split the project into management stages; the board decides at each stage boundary whether to continue |
| **Focus on products** | Define *what* must be delivered (product descriptions with quality criteria) before planning *how* |
| **Tailor to suit the project** | Adapt processes, documents and roles to the project's size, risk and context |

### The 7 practices: managed throughout the project

| Practice | Answers the question | Key documents |
|---|---|---|
| **Business case** | Why are we doing this? Is it still worth it? | Business case, benefits management approach |
| **Organizing** | Who decides, who does, who checks? | Project management team structure, role descriptions, communication approach |
| **Plans** | What, how, when, and for how much? | Project plan, stage plans, team plans, product descriptions |
| **Quality** | What does "good enough" mean, and how do we check it? | Project product description, quality management approach, quality register |
| **Risk** | What could go wrong, or better than expected? | Risk management approach, risk register |
| **Issues** | How do we handle changes and problems? | Issue management approach, issue register, issue reports, change control |
| **Progress** | Where are we compared with the plan? Are we within tolerance? | Checkpoint and highlight reports, exception report, end stage report |

### The 7 processes: the life of a PRINCE2 project

```mermaid
flowchart LR
    SU["Starting up<br/>a project (SU)<br/>pre-project"] --> IP["Initiating<br/>a project (IP)"]
    IP --> SB1["Managing a<br/>stage boundary (SB)"]
    SB1 --> CS["Controlling<br/>a stage (CS)"]
    CS <--> MP["Managing product<br/>delivery (MP)<br/>the team's work"]
    CS --> SB2["Managing a<br/>stage boundary (SB)"]
    SB2 -->|"next stage"| CS
    CS -->|"final stage"| CP["Closing<br/>a project (CP)"]
    DP["Directing a project (DP): the project board<br/>authorises initiation, each stage and closure"] -.-> IP
    DP -.-> SB1
    DP -.-> SB2
    DP -.-> CP
```

| Process | Who | What happens | Main outputs |
|---|---|---|---|
| **Starting up a project** | Executive, project manager | Is the idea worth initiating? Appoint the team; capture lessons from earlier projects; outline the business case | Project brief, outline business case, plan for the initiation stage |
| **Directing a project** | Project board | Makes the key decisions: authorise initiation, the project, each stage, exceptions and closure. Gives direction; doesn't manage day to day | Authorisations and decisions |
| **Initiating a project** | Project manager | Lays the foundation: the management approaches, the project plan, a detailed business case | **PID** (project initiation documentation) |
| **Controlling a stage** | Project manager | Assigns work packages, monitors progress, handles risks and issues, reports to the board, escalates exceptions | Work packages, highlight reports, issue and risk registers |
| **Managing product delivery** | Team manager | The team builds the products and reports progress through checkpoints | Products, checkpoint reports, quality records |
| **Managing a stage boundary** | Project manager | Reports on the finished stage, plans the next one, updates the business case | End stage report, next stage plan, or an exception plan |
| **Closing a project** | Project manager | Confirms acceptance, hands over, evaluates the project, recommends closure to the board | End project report, lessons report, follow-on actions |

**The roles:** the **project board** has three roles:
- the **Executive**, who owns the business case;
- the **Senior User(s)**, who speak for the people who'll use the result;
- the **Senior Supplier(s)**, who speak for the people who'll build it.

Then there's the **project manager**, one or more **team managers**, **project assurance** (independent checks for the board), a **change authority** and **project support**. One person can hold several roles in a small project, but the Executive is always **one** person.

## The courses and certifications

| | **PRINCE2 7 Foundation** | **PRINCE2 7 Practitioner** |
|---|---|---|
| For | Anyone working in or alongside a PRINCE2 project | Project managers who must *apply and tailor* PRINCE2 |
| Prerequisite | None | PRINCE2 7 Foundation, or one of: PRINCE2 6 (Foundation or Practitioner), **PMP**, CAPM, IPMA levels A–D, PPQ |
| Exam | **60** multiple-choice questions, **60 minutes** | Scenario-based: 70 marks, **150 minutes** |
| Pass mark | **60%** (36 of 60) | **60%** (42 of 70) |
| Book allowed? | No (closed book) | **Yes**: only the official PRINCE2 7 manual |
| Typical course | 2–3 days | 2 days after Foundation (often booked together as a 5-day course) |
| Tests | Remembering and understanding the method | Applying and tailoring it to a scenario |

| Other PRINCE2 certifications | For |
|---|---|
| **PRINCE2 Agile** Foundation and Practitioner | Combining PRINCE2's governance with Scrum, Kanban and other agile ways of working inside the stages |
| **MSP** (Managing Successful Programmes) | Programme management: many related projects delivering one change |
| **P3O**, **MoR** | Portfolio, programme and project offices; risk management |

**How to take it:**
- **Training:** through a PeopleCert **Accredited Training Organisation (ATO)**, in class or online. Self-study is allowed too.
- **The exam:** online with a remote proctor, at a test centre, or at the end of an ATO course. Many ATOs include the exam voucher, and some sell a cheaper retake.
- **Keeping it:** PeopleCert has rules for keeping certificates current (re-taking the exam, or a membership with continuing professional development). Check the current rule for your level on peoplecert.org.

## Resources to prepare

| Resource | Why | Notes |
|---|---|---|
| ***Managing Successful Projects with PRINCE2*, 7th edition** (the official manual) | The source of every exam question; the **only** book allowed in the Practitioner exam | Buy the print version if you take the Practitioner exam on paper or in a centre; tab the chapters |
| **Official syllabus and sample papers** from PeopleCert | The exact learning outcomes, and questions in the real style | Usually given by your ATO. Do every sample paper under exam timing |
| **An accredited course (ATO)** | Structured walk-through, exercises, exam practice | Look for PeopleCert accreditation on the provider's page |
| **Glossary** | Many questions test precise terms (stage vs work package, tolerance vs contingency) | Make flash cards |
| **Free study guides** | Short summaries of the principles, practices, processes and people | Several training providers publish free e-books; use them as a summary, not instead of the manual |
| **Quick reference card** | One page with all 7 × 7 × 7 | Good for the last revision days |
| **Practice-question sites** | Volume of practice | Quality varies; prefer questions based on the **7th** edition, because 6th-edition terms (such as "themes") are outdated |

### A study plan

| Week | Foundation | Practitioner |
|---|---|---|
| 1 | Read the manual: introduction, principles, people. Learn the roles | Re-read the processes with the practices next to them |
| 2 | Practices: one per day, with the documents each one uses | Tailoring chapter; how documents combine in small projects |
| 3 | Processes: who does what, in order. Draw the process model from memory | Sample paper 1, timed, with the manual; review every mistake and *where* in the manual the answer was |
| 4 | Two sample papers, timed (aim for 75%+ before booking) | Sample paper 2; practise finding pages fast (tabs, index) |

**Exam tips:**
- **Foundation:** read every question for words like *not* and *best*, and know which **role** does what.
- **Practitioner:** time is the problem, not the open book. Know the manual's layout so well that you look things up only to *confirm*, never to *learn*.

## Use cases

| # | Project | Why PRINCE2 fits | How to tailor it |
|---|---|---|---|
| 1 | **Public-sector or framework contract** (for example a government IT or security service) | Tenders often ask for a recognised method and PRINCE2-qualified staff; the board and stage gates match public-sector approval steps | Full set of roles; PID as the contract baseline; highlight reports at the cadence the authority requires |
| 2 | **Automotive supplier programme with OEM gates** | OEM sample phases (A, B and C samples, SOP) map onto **management stages**; the OEM's decision at each gate matches a stage boundary | Senior User = OEM representative; Senior Supplier = engineering lead; tolerances agreed per sample phase; quality register linked to ASPICE work products |
| 3 | **CSMS rollout for UN R155** | Clear business justification (no type approval without it); many departments involved, so roles must be explicit | Stages: gap analysis → processes and tooling → pilot → audit; exceptions escalate to the board when audit dates are at risk |
| 4 | **Outsourced development with a supplier** | Separates customer and supplier interests on the board; work packages are a clean contract interface | A work package for each supplier delivery; quality criteria in the product descriptions = acceptance criteria |
| 5 | **Software built with Scrum inside a governed programme** | The board wants stage control; the team wants sprints | **PRINCE2 Agile**: a stage holds several sprints; tolerances on time and cost are fixed, scope is flexible; the product owner works with the Senior User |
| 6 | **Small internal project** (for example a lab upgrade) | Even small projects benefit from a business case, stages and lessons | Heavy tailoring: one board member, a one-page PID, two stages, verbal checkpoints |

### Use case 2 in more detail: an ECU programme with OEM gates

| PRINCE2 | What happens |
|---|---|
| Starting up | The OEM's request for quotation; Executive named (the supplier's programme director); a lessons log from the last ECU programme |
| Initiating | PID: the project plan aligned to the OEM's milestones, quality approach (ASPICE, ISO 26262 and ISO/SAE 21434 work products), risk register |
| Stage 1: A-sample | Work packages for hardware, base software and security; highlight reports to the board every 2 weeks |
| Stage boundary | End stage report; the OEM's A-sample review; the board decides: B-sample stage authorised |
| Exception | The HSM supplier is 6 weeks late, beyond the time tolerance: exception report → the board approves an exception plan |
| Closing | After SOP: handover to series maintenance; end project report; lessons report: "agree the key ceremony with the OEM in stage 1" |

[← Back to project management](../README.md)
