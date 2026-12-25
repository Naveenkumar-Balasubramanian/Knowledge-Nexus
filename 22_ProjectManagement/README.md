# Project management: PMP, PRINCE2, Scrum and Kanban compared

> [!WARNING]
> **Heads-up: how this content was made.** This page was written **with the help of Claude** (Anthropic's AI assistant). Exam and certification facts were checked against the official PMI, PeopleCert, Scrum.org and Kanban pages and current exam guides on **25 December 2026**. They change often, so confirm on the official sites before you book. PMP®, PMBOK®, PRINCE2® and Professional Scrum™ are trademarks of their owners.

| Page | What's in it |
|---|---|
| [**PMP**](PMP/README.md) | The PMP exam; the PMBOK Guide 8th edition; **a step-by-step flow from the idea to decommissioning**; five use cases |
| [**PRINCE2**](PRINCE2/README.md) | The PRINCE2 7 method; the Foundation and Practitioner courses and exams; **resources and a study plan**; six use cases |
| This page | **[Comparison](#comparison)** of PMP, PRINCE2, Scrum and Kanban; [how their life cycles line up](#the-same-project-four-ways); [the same idea under different names](#same-idea-different-names); [Kanban](#kanban-in-more-detail) and [Scrum](#scrum-in-more-detail) in more detail; [which to choose](#which-to-choose) |

## The short version

- **PMP** is a *certification* for project managers, built on PMI's body of knowledge. It answers: *what does a good project manager know and do?* It covers predictive, agile and hybrid ways of working.
- **PRINCE2** is a *method*. It answers: *who decides what, when, and with which documents?* It's strongest on governance.
- **Scrum** is a lightweight *framework* for building a product in short fixed cycles (sprints) with a small self-managing team.
- **Kanban** is a *method for managing flow*. You make the work visible, limit how much is in progress, and improve step by step. There are no sprints and no prescribed roles.

They aren't rivals. Large organisations often **combine** them: PRINCE2 or PMI-style governance at the top, Scrum or Kanban for the teams inside it.

## Comparison

| | **PMP** (PMI / PMBOK) | **PRINCE2 7** | **Scrum** | **Kanban** |
|---|---|---|---|---|
| **What it is** | A certification, plus a body of knowledge and standard (PMBOK Guide 8th edition, 2025) | A project management method (manual, 2023) | A team framework (*Scrum Guide*, 2020: 13 pages) | A method for improving flow (*Kanban Method* by Kanban University; also *The Kanban Guide*, 2025) |
| **Owner** | Project Management Institute (USA) | PeopleCert (acquired AXELOS in 2021) | Ken Schwaber and Jeff Sutherland (Scrum.org and Scrum Alliance certify) | Kanban University (David J. Anderson); ProKanban.org (Daniel Vacanti) |
| **Main idea** | Knowledge and judgement: choose the right approach and processes for each project | Control: business justification, stages, tolerances, clear roles | Deliver a usable increment every sprint, inspect and adapt | Visualise the work, limit work in progress, manage flow, improve gradually |
| **Structure** | 6 principles, 7 performance domains, 5 focus areas, 40 processes | 7 principles, 7 practices, 7 processes, people, project context | 3 accountabilities, 5 events, 3 artifacts | Change and service principles, 6 general practices; flow metrics |
| **Life cycle** | Any: predictive, agile or hybrid | Management stages with board decisions at each boundary | Repeated sprints (1–4 weeks) | Continuous flow, no fixed cycles |
| **Roles** | Project manager, sponsor, team; not fixed | Project board (Executive, Senior User, Senior Supplier), PM, team manager, assurance, support | Product Owner, Scrum Master, Developers | None required: keep your current roles (optional service delivery and flow managers) |
| **Planning** | Plan up front (predictive) or progressively (agile), as fits | Product-based: define products, then plan; detailed plan for the next stage only | Product backlog; sprint planning each sprint | Pull work when there's capacity; forecasting from flow data |
| **Change** | Integrated change control | Issue and change control; exceptions beyond tolerance go to the board | Welcomed: reorder the backlog; sprint goal protected | Any time: new work enters the queue when there's room |
| **Progress measured by** | Baselines, earned value, burn-ups | Highlight reports against stage plans and tolerances | Working increment; burn-down and burn-up | Cycle time, throughput, work item age, cumulative flow |
| **Documents** | As needed (charter, plans, registers) | Many defined management products (PID, reports), tailored | Few: backlog, increment, Definition of Done | Board and explicit policies; few documents |
| **Strengths** | Broad, recognised worldwide, covers all approaches | Governance, accountability, fits contracts and public sector | Fast feedback, focus, team ownership | Easy to start (no reorganisation), great for continuous work |
| **Weaknesses** | Not a step-by-step method; heavy to study | Can become document-heavy if not tailored; less on people skills and techniques | Little on budgets, contracts and governance above the team | Little on deadlines, budgets and governance; needs discipline on WIP limits |
| **Best for** | PMs on any kind of project, especially in the Americas, the Middle East and Asia | Governed, contract-based or public-sector projects; UK, Europe, Australia | Product development with changing requirements | Support, operations, maintenance, security operations, ticket-driven work |
| **Entry certification** | CAPM (no experience needed) | PRINCE2 7 Foundation | PSM I (Scrum.org) or CSM (Scrum Alliance) | Team Kanban Practitioner (Kanban University); PSK I (Scrum.org) |
| **Main certification** | **PMP**: 180 questions, 240 minutes; needs 3–5 years' experience and 35 hours of training; 60 PDUs every 3 years | **PRINCE2 7 Practitioner**: 150 minutes, open book, 60% to pass | **PSM I**: 80 questions, 60 minutes, **85%** to pass, USD 200, no expiry | **Kanban Management Professional** (KMP): two classes (System Design, Systems Improvement) |
| **Effort to certify** | High: typically 2–3 months of study | Medium: a 5-day course for both levels | Low to medium: self-study is enough for PSM I | Course-based (2 days per class) |

## The same project, four ways

How the life cycles line up, from start to finish:

```mermaid
flowchart LR
    subgraph KB["Kanban"]
        direction LR
        d1["Map the current<br/>workflow"] --> d2["Continuous flow:<br/>pull, limit WIP,<br/>review metrics"] --> d3["Improve<br/>step by step"]
    end
    subgraph SC["Scrum"]
        direction LR
        c1["Product goal +<br/>backlog"] --> c2["Sprint, sprint, sprint<br/>(plan, daily, review,<br/>retrospective)"] --> c3["Release /<br/>product goal met"]
    end
    subgraph P2["PRINCE2"]
        direction LR
        b1["Starting up +<br/>Initiating (PID)"] --> b2["Stage 1 ... Stage n<br/>(board decides at<br/>each boundary)"] --> b3[Closing]
    end
    subgraph PMI["PMP / PMBOK"]
        direction LR
        a1[Initiating] --> a2[Planning] --> a3["Executing +<br/>Monitoring and Controlling"] --> a4[Closing]
    end
```

In practice, a **hybrid** is common:
- the PRINCE2 or PMI life cycle gives the **gates and the budget**;
- each stage contains **Scrum sprints** for development;
- **Kanban** runs the support and vulnerability-handling work that never ends.

## Same idea, different names

| Idea | PMP / PMBOK | PRINCE2 | Scrum | Kanban |
|---|---|---|---|---|
| Why we do it | Business case, benefits management plan | Business case (checked every stage) | Product goal | Service purpose; customer needs |
| The authorising document | Project charter | Project brief → PID | – | – |
| Who funds and decides | Sponsor | Executive (on the project board) | Stakeholders; the Product Owner decides the order of work | Service request manager (optional) |
| Who speaks for the users | Stakeholders, customer | Senior User | Product Owner | Customer, service request manager |
| Day-to-day leader | Project manager | Project manager | Scrum Master serves; Developers self-manage | Flow manager (optional) |
| Unit of planned work | Work package (WBS) | Work package | Product backlog item | Work item (card) |
| Fixed time window | Phase | Management stage | Sprint | – (continuous) |
| Go / no-go point | Phase gate | Stage boundary | Sprint review | Replenishment and delivery planning meetings |
| Allowed deviation | Thresholds, variance | Tolerances | Sprint goal fixed, scope negotiable | WIP limits, service level expectation |
| Status report | Status / performance report | Highlight report | Sprint review, burn-down | Cumulative flow diagram, flow metrics |
| Learning | Lessons-learned register | Lessons log / report | Retrospective | Feedback loops (operations and strategy reviews) |
| "Done" | Acceptance criteria, scope validation | Quality criteria in product descriptions | Definition of Done | Explicit policies per column |

## Kanban in more detail

Kanban began in Toyota's factories and was adapted to knowledge work by David J. Anderson. Its **first rule is to start with what you do now**: you don't reorganise, rename roles or introduce sprints.

**Principles (Kanban University):**
- **Change management:** start with what you do now; pursue incremental, evolutionary change; respect current processes, roles and titles; encourage leadership at every level.
- **Service delivery:** focus on customers' needs and expectations; manage the work, not the workers (people organise themselves around the flow); review the service network and its policies regularly.

**The six general practices:**

| Practice | In practice |
|---|---|
| **Visualise** | A board with a column for each real step of your work, including the waiting steps ("ready for review"). Hidden work becomes visible |
| **Limit work in progress (WIP)** | A maximum number of cards per column. Finish before you start something new: this is what turns a board into Kanban |
| **Manage flow** | Watch for cards that wait or age; remove blockers; smooth the flow |
| **Make policies explicit** | Write down the rules: what "ready" and "done" mean for each column, and how urgent items are handled (classes of service) |
| **Implement feedback loops** | Regular short reviews: daily at the board; replenishment (what to pull in next); delivery planning; service and operations reviews |
| **Improve collaboratively, evolve experimentally** | Change one thing, measure the effect on the flow metrics, keep it or undo it |

**Flow metrics** (*The Kanban Guide*):

| Metric | What it measures |
|---|---|
| **WIP** | How many items are started but not finished |
| **Throughput** | How many items are finished per week |
| **Work item age** | How long an unfinished item has been in progress |
| **Cycle time** | How long finished items took from start to finish |
| **Service level expectation** | A forecast such as "85% of items finish within 10 days", taken from past cycle times |

**A Kanban use case from this repository's world: a vulnerability-handling (PSIRT) team**

| Column | WIP limit | Policy (definition of done for the column) |
|---|---|---|
| Reported | – | Report logged with the product, version and reporter |
| Triage | 5 | Reproduced or rejected; severity (CVSS) and affected products set |
| Fix in progress | 4 | Fix developed and reviewed |
| Verify | 3 | Fix tested; regression tests pass |
| Release and advise | 2 | Update released; advisory published; authorities informed if required (for example under the [CRA](../20_Regulatory/CRA/README.md)) |
| Done | – | Reporter thanked; lessons noted |

- **Classes of service:** **expedite** (actively exploited: may break the WIP limit and jumps the queue); **fixed date** (an embargo or disclosure deadline); **standard**.
- **Metrics:** cycle time per severity, against the service level expectation (for example "critical fixed within 14 days, 85% of the time").

Other good fits for Kanban: an IT support desk, a SOC alert queue, a maintenance team for an ECU in series production, a test-lab request queue, and your own study list.

**Certifications:**
- **Kanban University:** Team Kanban Practitioner (TKP, a one-day introduction) and **Kanban Management Professional** (KMP: the Kanban System Design and Kanban Systems Improvement classes), then Kanban Coaching Professional.
- **Scrum.org:** **Professional Scrum with Kanban** (PSK I, USD 200), for Scrum teams that add Kanban practices.
- **ProKanban.org:** Professional Kanban (PK I), based on *The Kanban Guide*.

## Scrum in more detail

| Scrum element | What it is |
|---|---|
| **Product Owner** | One person who orders the product backlog to maximise value |
| **Scrum Master** | Helps the team and the organisation use Scrum well, and removes impediments |
| **Developers** | Everyone who builds the increment (not only programmers) |
| **Sprint** | A fixed period of up to one month; a new sprint starts right after the previous one |
| **Sprint planning → daily Scrum → sprint review → sprint retrospective** | The events inside each sprint: what and how; a 15-minute daily sync; show the result and adapt the backlog; improve the way of working |
| **Product backlog → sprint backlog → increment** | The artifacts, each with a commitment: **product goal**, **sprint goal**, **Definition of Done** |

**Certifications:**
- **Scrum.org:** **PSM I** (80 questions, 60 minutes, 85% to pass, USD 200; no course required and no expiry).
- **Scrum Alliance:** **CSM** (a 2-day course, then an exam).
- **PMI:** PMI-ACP, if you want an agile certification from PMI.

## Which to choose

| Your situation | Good choice |
|---|---|
| You want one certification recognised almost everywhere, for any kind of project | **PMP** (or **CAPM** first if you have under 3 years' experience) |
| You work with UK, European or Australian public sector or large enterprises, or in tenders that name PRINCE2 | **PRINCE2 7 Foundation → Practitioner** |
| You build software or products with changing requirements in a small team | **Scrum** (PSM I) |
| Your work arrives continuously (support, operations, security tickets, maintenance) | **Kanban** (TKP or PSK I) |
| A large programme with gates **and** agile teams (for example an automotive ECU programme) | **Hybrid**: PRINCE2 or PMI governance, Scrum in development, Kanban for support. PMP already covers hybrid; PRINCE2 Agile adds the official combination |

### Other well-known frameworks

| Framework | In one line |
|---|---|
| **IPMA ICB4** | The International Project Management Association's competence baseline; certification levels A–D, strong in Europe |
| **SAFe** (Scaled Agile Framework) | Agile for many teams at once: release trains, programme increments; popular in large companies, including automotive |
| **PRINCE2 Agile** | The official PRINCE2 + agile combination |
| **PMI-ACP** | PMI's agile certification (Scrum, Kanban, Lean, XP) |
| **Lean** | Remove waste, deliver value in a continuous flow (Kanban's roots) |
| **Critical Chain (CCPM)** | Scheduling around the constraint and shared buffers, rather than task estimates |

### In automotive and security projects

Whatever framework you choose, regulated automotive work adds its own **project-level obligations**, and the project manager must plan for them:

| Standard | Project management duty |
|---|---|
| **ASPICE** (Automotive SPICE) | The project management process (**MAN.3**) and risk management (MAN.5) are assessed by OEMs |
| **ISO 26262** (functional safety) | A **safety plan** and safety case, and independent confirmation measures |
| **ISO/SAE 21434** (cybersecurity) | A **cybersecurity plan**, TARA, cybersecurity case, and post-development activities (monitoring, updates, end of support) |
| **UN R155 / R156** | The organisation needs a CSMS and an SUMS; projects must fit into them |
| **EU CRA** | A support period with security updates, vulnerability handling and reporting; see [CRA](../20_Regulatory/CRA/README.md) |

The [PMP page](PMP/README.md) shows where each one fits in the step-by-step flow, all the way to decommissioning.

[← Back to Knowledge Nexus](../README.md)
