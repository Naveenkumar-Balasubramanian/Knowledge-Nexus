# PMP: a project from start to decommission, step by step

> [!WARNING]
> **Heads-up: how this content was made.** This page was written **with the help of Claude** (Anthropic's AI assistant). The exam and PMBOK facts were checked against PMI's pages and current exam-prep guides on **25 December 2026**; PMI changes fees, rules and exam outlines, so confirm on [pmi.org](https://www.pmi.org/certifications/project-management-pmp) before you apply. PMP®, PMBOK® and PMI® are marks of the Project Management Institute. This page paraphrases their ideas; it doesn't copy their text.

[← Project management](../README.md) · Compare: [PMP vs PRINCE2 vs Scrum](../README.md#comparison) · Next: [PRINCE2](../PRINCE2/README.md)

**PMP** (Project Management Professional) is PMI's certification for experienced project managers. It doesn't prescribe *one* method. It tests whether you can run a project with any approach: **predictive** (plan first), **agile** (deliver in short cycles) or **hybrid** (a mix). Its knowledge base is the **PMBOK® Guide**.

This page gives you:

1. [The exam in one table](#the-exam-in-one-table)
2. [How the PMBOK Guide 8th edition is built](#how-the-pmbok-guide-8th-edition-is-built)
3. [**The step-by-step flow, from the idea to decommissioning**](#the-step-by-step-flow-from-idea-to-decommission): the main part
4. [Use cases](#use-cases): five projects from this repository's world, run with this flow
5. [How to prepare](#how-to-prepare)

## The exam in one table

| Item | Current rule (exam since 9 July 2026) |
|---|---|
| Questions | 180, of which 170 count and 10 are unscored trial questions |
| Time | 240 minutes, with two 10-minute breaks |
| Domains | **People 33%** · **Process 41%** · **Business Environment 26%** (before July 2026: 42 / 50 / 8) |
| Approaches tested | Predictive, agile and hybrid, mixed into every domain; new topics include AI, sustainability and value delivery |
| Question types | Multiple choice, multiple response, matching, hotspot, and scenario and graphic-based sets |
| Eligibility | Secondary school + **60 months** leading projects in the last 8 years; or a four-year degree + **36 months**; or a PMI-accredited (GAC) degree + **24 months**. Plus **35 hours** of project management training, or an active CAPM |
| Training rule | From 1 December 2026, live instructor-led classes count only if the provider meets PMI's new criteria (see PMI's *How to apply* page) |
| Where | Pearson VUE test centre, or online with a remote proctor |
| Keep it | 60 PDUs (professional development units) every 3 years |
| Fee | Lower for PMI members; check pmi.org for the current price in your country |

## How the PMBOK Guide 8th edition is built

The 8th edition (November 2025) is what the July 2026 exam tests. It combines the *principles* of the 7th edition with the *processes* of the 6th:

| Part | Count | What it is |
|---|---|---|
| **Principles** | 6 | How a project manager should think and act: for example, be an accountable leader, build an empowered culture, integrate sustainability |
| **Performance domains** | 7 | Areas of work: **Governance, Scope, Schedule, Finance, Stakeholders, Resources, Risk** |
| **Focus areas** | 5 | The stages of the work: **Initiating, Planning, Executing, Monitoring and Controlling, Closing** (the old "process groups") |
| **Processes** | 40 | Named activities, each in one domain and one focus area. They are *non-prescriptive*: use the ones your project needs |

The flow below is built on the five focus areas. It adds the steps **before** a project starts and **after** it closes, because a product you deliver must also be operated, supported and finally retired.

## The step-by-step flow, from idea to decommission

```mermaid
flowchart LR
    P0["0. Idea and<br/>business case"] --> G0{{"Approve?"}}
    G0 -->|yes| P1["1. Initiating<br/>charter, stakeholders"]
    P1 --> P2["2. Planning<br/>scope, schedule, cost,<br/>risk, quality, approach"]
    P2 --> P3["3. Executing<br/>build, test, deliver"]
    P3 <--> P4["4. Monitoring and<br/>Controlling<br/>measure, change control"]
    P4 -->|"big change:<br/>re-plan"| P2
    P3 --> P5["5. Closing<br/>acceptance, handover,<br/>lessons learned"]
    P5 --> P6["6. Operate and sustain<br/>support, updates,<br/>benefits tracking"]
    P6 --> P7["7. Decommission<br/>retire, migrate,<br/>destroy, revoke"]
    G0 -->|no| X(["Stop: no project"])
```

Steps 1–5 are **the project**. Steps 0, 6 and 7 belong to the **product life cycle** around it. They're often owned by other people, but a good project plans for them from day one: what isn't designed for support and retirement becomes expensive later.

### Step 0: Idea and business case *(before the project)*

| | |
|---|---|
| **Goal** | Decide whether the project is worth doing |
| **Activities** | Describe the problem or opportunity; compare options, including "do nothing"; estimate costs, benefits and the main risks; check strategic fit and regulatory triggers |
| **Outputs** | **Business case**; **benefits management plan** (what value, when, measured how); a proposed sponsor |
| **Gate** | A decision-maker (portfolio board, sponsor) approves, rejects or defers |
| **Security and automotive add-ons** | A first cybersecurity relevance check (does the item touch a vehicle network, keys or personal data?); regulatory scan (UN R155/R156, [CRA](../../20_Regulatory/CRA/README.md)); first estimate of the **support period**, because a long support period costs money |

### Step 1: Initiating

| | |
|---|---|
| **Goal** | Authorise the project and give the project manager the authority to use resources |
| **Activities** | Write the **project charter**; name the sponsor and the project manager; identify stakeholders and how much each one cares and can influence; record the first high-level risks and assumptions |
| **Outputs** | Signed **charter** (purpose, objectives, success criteria, high-level scope and milestones, budget envelope, PM's authority); **stakeholder register**; **assumption log** |
| **Gate** | The sponsor signs the charter |
| **Security add-ons** | Name a **cybersecurity manager** and a **safety manager** if needed; record security and compliance objectives in the charter, so they get budget |

### Step 2: Planning

| | |
|---|---|
| **Goal** | Decide *how* the project will reach its objectives, enough to start, then refine as you learn |
| **Activities** | Choose the **development approach** (predictive, agile or hybrid) and the life cycle; collect requirements; define scope and break it into a **WBS** (or a product backlog); estimate and sequence work into a **schedule**; build the **budget**; plan quality, resources, communications, procurement and stakeholder engagement; identify, analyse and plan responses to **risks** |
| **Outputs** | **Project management plan** with its baselines (scope, schedule, cost); requirements and traceability; risk register; RACI (who is Responsible, Accountable, Consulted, Informed); communications plan; procurement documents |
| **Gate** | Plan reviewed; **kick-off meeting** held |
| **Security add-ons** | **Cybersecurity plan** (ISO/SAE 21434: the work products, who does them and when); **TARA** (threat analysis and risk assessment) planned early, since its results become requirements; security testing (fuzzing, penetration test) and vulnerability handling in the schedule; supplier **cybersecurity interface agreement** in procurement |

### Step 3: Executing

| | |
|---|---|
| **Goal** | Do the work and produce the deliverables |
| **Activities** | Lead and develop the team; build, integrate and test; **manage quality** (follow the processes that prevent defects); run procurements and manage suppliers; keep stakeholders engaged and informed; manage knowledge and lessons as you go |
| **Outputs** | **Deliverables**; work performance data; issue log; updated lessons-learned register |
| **Security add-ons** | Secure coding (for example [MISRA C / CERT](../../10_Coding-Rules/README.md)); code reviews; key provisioning with ⛔ irreversible steps (fuses, OTP) done only under a reviewed procedure; security test execution |

### Step 4: Monitoring and Controlling *(runs in parallel with step 3)*

| | |
|---|---|
| **Goal** | Know where you are compared with the plan, and decide what to do about differences |
| **Activities** | Measure progress against the baselines (for example **earned value**: SPI and CPI); **integrated change control**, where every change to scope, schedule or cost goes through one decision path; validate scope with the customer; control quality (inspect and test); monitor risks and trigger responses; report status |
| **Outputs** | Performance reports; **approved or rejected change requests**; updated plans and forecasts |
| **Rule of thumb** | A small deviation is handled by the project manager; a deviation beyond the agreed tolerance goes to the sponsor (see PRINCE2's *manage by exception*, a good habit for any project) |
| **Security add-ons** | New vulnerabilities in third-party components handled as change requests; security KPIs (open findings by severity); re-run the TARA if the architecture changes |

### Step 5: Closing

| | |
|---|---|
| **Goal** | Finish the project formally, hand over and learn |
| **Activities** | Get formal **acceptance** of the deliverables; **transition** to operations or the customer (documents, training, support contract); close contracts and pay suppliers; release the team; final report; **lessons learned**; archive the records |
| **Outputs** | Acceptance certificate; transition and handover package; final report; lessons-learned register; archived project files |
| **Gate** | Sponsor confirms closure |
| **Security add-ons** | **Cybersecurity case** and release for post-development (ISO/SAE 21434); handover of the vulnerability-monitoring duty to the PSIRT or operations team; access rights of the project team removed |

### Step 6: Operate and sustain *(after the project)*

| | |
|---|---|
| **Goal** | Run the product and actually achieve the benefits from step 0 |
| **Activities** | Support and maintenance; **security updates** for the whole support period; incident and vulnerability handling; measure benefits against the benefits management plan; small changes become operational work, big ones become new projects |
| **Outputs** | Benefits reports; release notes; vulnerability advisories |
| **Regulatory note** | UN R156 (software update management) and the [CRA](../../20_Regulatory/CRA/01-Implementation.md) require updates for a defined period. The project must have **designed** for it: an update mechanism, signing keys, a team and a budget |

### Step 7: Decommission *(end of life)*

Decommissioning is often a **project of its own**, run with steps 1–5 again. Its scope is to retire the product safely:

| | |
|---|---|
| **Goal** | Retire the product or system without leaving risks, data or costs behind |
| **Activities** | Announce end-of-support to customers in time; **migrate** users and data to the successor; decide what data to keep (legal retention) and what to delete; **securely erase** or destroy storage; **revoke certificates and keys**, and retire signing keys under control; shut down servers and close firewall rules and accounts; cancel licences and contracts; update the asset inventory and SBOM records |
| **Outputs** | Decommissioning plan and checklist; data-disposal and key-destruction records (who, when, how); final notification to customers and authorities where required |
| **Security pitfalls** | Forgotten DNS names and cloud buckets (they can be taken over); backup copies still holding personal data; an old signing key that still verifies firmware on vehicles in the field. ⛔ Destroying a root or signing key is **irreversible**: confirm no product still depends on it first |

## Use cases

| # | Project | Approach | Where the flow matters most |
|---|---|---|---|
| 1 | **Secure boot on a new ECU** for a vehicle programme | **Hybrid**: predictive milestones fixed by the vehicle programme (samples, SOP), agile sprints inside for the software | Step 2: cybersecurity plan and TARA early. Step 3: ⛔ fuse provisioning procedure. Step 5: cybersecurity case. Step 7: signing keys must outlive the last vehicle in the field |
| 2 | **Set up a CSMS** (cybersecurity management system) for UN R155 approval | **Predictive**: an organisational project with an audit date | Step 1: the executive sponsor. Step 2: processes, roles, training plan. Step 5: transition to the line organisation. Step 6: the CSMS must be *kept* running for re-assessment |
| 3 | **Roll out an internal AI agent** that reads tickets and drafts answers | **Agile**: short sprints with real users | Step 2: AI risks in the risk register ([AI attacks](../../11_AI-Agents/AI-Attacks/README.md)). Step 4: quality measured with evals. Step 6: model updates and monitoring. Step 7: delete stored prompts and embeddings |
| 4 | **Build a home security lab** (boards, network, tools) | **Light predictive**: a one-page charter, a checklist, a small budget | Tailoring: use only what helps. Step 2: an isolated network and fake data. Step 7: wipe the boards and revoke lab keys when done |
| 5 | **Retire a legacy telematics back end** | **Predictive**, as its own project | Step 7 *is* the project: migrate customers, keep logs for the legal period, revoke device certificates, shut down endpoints, remove DNS records |

### Use case 1 in more detail: secure boot on a new ECU

| Step | What happens |
|---|---|
| 0 | The business case: the OEM requires secure boot for R155 approval; without it, no contract |
| 1 | Charter signed by the ECU programme manager; the cybersecurity manager named; customer and HSM supplier are key stakeholders |
| 2 | Hybrid life cycle: programme gates (A, B and C samples, SOP) fixed; software in 2-week sprints. TARA → security requirements → backlog. Risk register: "HSM driver late", "key ceremony needs the OEM", "⛔ wrong fuse values brick the samples" |
| 3 | Sprints build the boot chain; an independent review of the fuse-programming script; key ceremony with the OEM's PKI team |
| 4 | Burn-up chart per sprint; earned value against the programme milestones; a change request when the OEM adds anti-rollback |
| 5 | Cybersecurity case accepted by the OEM; production key-provisioning handed to the plant; lessons: "start the key ceremony 3 months earlier" |
| 6 | Field vulnerability monitoring; signed updates through the OTA campaign process |
| 7 | End of support announced; signing keys kept under control until the last update window closes, then destroyed with a record |

## How to prepare

| Week | Focus |
|---|---|
| Before you start | Check eligibility; collect your project experience (each project, your role, the dates); complete the 35 hours of training |
| 1–2 | Read the **Exam Content Outline (July 2026)**: it's the real syllabus. Skim the PMBOK Guide 8th edition structure |
| 3–6 | One domain at a time: People, then Process, then Business Environment. Learn the predictive *and* the agile way to handle each situation |
| 7–8 | Practice questions every day; review *why* each wrong answer is wrong. PMI's own practice exam is the closest to the real one |
| 9–10 | Two full, timed mock exams (240 minutes); fix weak areas; book the exam |

**Official resources:** PMI's PMP page and the *Exam Content Outline*; the *PMBOK® Guide 8th edition* (free to PMI members as a PDF); PMI's practice exam and Study Hall; the *Agile Practice Guide*. Most candidates also take a course from a PMI Authorized Training Partner.

**Exam mindset:** answer as an ideal project manager following PMI's approach, not necessarily as your company does. Typically: understand the situation first, collaborate with the team, follow the change process, and escalate only when it's beyond your authority.

[← Back to project management](../README.md)
