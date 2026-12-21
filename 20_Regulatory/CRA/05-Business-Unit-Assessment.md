# CRA assessment for a whole business unit: step by step

> [!WARNING]
> **Heads-up: how this content was made.** This page was written **with the help of Claude** (Anthropic's AI assistant) in **December 2026**. It is an engineering and programme-management aid that paraphrases the Cyber Resilience Act (Regulation (EU) 2024/2847) and the Commission guidance of 27 July 2026. It is **not legal advice**. Involve legal/compliance, and check the official text before you decide on scope or classification.

[← CRA](README.md) · [What to implement](01-Implementation.md) · [FAQ](02-FAQ.md) · [Per-product checklist](03-Checklist.md) · [8 key challenges](04-Key-Challenges-Industry-View.md) · [Requirements and expectations (99 rows)](06-Requirements-and-Expectations.md)

**When to use this page:** you are responsible for a **business unit** (BU) with many products (hardware, firmware,
software, apps, cloud back-ends) and you must answer three questions:

1. Which of our products are in scope, and in which class?
2. How far is each product, and the BU as a whole, from compliance?
3. What must we do, in what order, and at what cost, before **11 Dec 2027**, with reporting already live since **11 Sep 2026**?

The [per-product checklist](03-Checklist.md) is for one product. This page is the **portfolio** level: it tells you
how to organise the assessment, which questions to ask whom, and what to produce at each step.

Two templates go with it (open them in Excel or Google Sheets):

| File | Use |
|---|---|
| [BU-Product-Inventory-Template.csv](BU-Product-Inventory-Template.csv) | one row per product or variant: scope, class, role, support period, gap score, owner |
| [BU-Assessment-Questions.csv](BU-Assessment-Questions.csv) | every question on this page, with who to ask, answer, evidence and status columns (generated from this page by `make_csv.py`) |

---

## The assessment in one picture

```mermaid
flowchart LR
  P0["Phase 0<br/>Mobilise<br/>(1-2 weeks)"] --> P1["Phase 1<br/>Product inventory<br/>(2-4 weeks)"]
  P1 --> P2["Phase 2<br/>Scope and<br/>classification"]
  P2 --> P3["Phase 3<br/>Reporting readiness<br/>(urgent: live now)"]
  P2 --> P4["Phase 4<br/>BU process gap<br/>(PSIRT, SDL, docs)"]
  P2 --> P5["Phase 5<br/>Product gap<br/>per family"]
  P2 --> P6["Phase 6<br/>Supply chain and<br/>open source"]
  P4 --> P7["Phase 7<br/>Prioritise, budget,<br/>roadmap"]
  P5 --> P7
  P6 --> P7
  P3 --> P7
  P7 --> P8["Phase 8<br/>Execute and track<br/>to Dec 2027"]
  P8 --> P9["Phase 9<br/>Steady state<br/>after Dec 2027"]
```

| Phase | Main output | Typical owner |
|---|---|---|
| 0 Mobilise | Sponsor, core team, RACI, plan | BU head + CRA lead |
| 1 Inventory | Complete product list with data | Product management |
| 2 Scope and class | In/out of scope, class and role per product, signed off | CRA lead + legal |
| 3 Reporting | Working Art. 14 process, SRP access, drill done | PSIRT |
| 4 BU process gap | Gap list for PSIRT, SDL, risk assessment, documentation, updates | Security / quality |
| 5 Product gap | Annex I gap score per product family | Engineering leads |
| 6 Supply chain | Supplier and open-source risk list, contract actions | Procurement + engineering |
| 7 Roadmap | Prioritised plan, budget, product decisions | BU head |
| 8 Execute | Evidence in technical files, CE-marking ready | Everyone |
| 9 Steady state | Monitoring, reporting, updates for the support period | PSIRT + product owners |

---

## Phase 0: Mobilise (1 to 2 weeks)

**Goal:** someone owns it, the right people are in the room, and everyone uses the same definitions.

**Questions to ask**

- [ ] **Q0.1** Who is the accountable executive sponsor for CRA in this BU? *(BU head)*
- [ ] **Q0.2** Who is the day-to-day CRA lead, and how much of their time is allocated? *(BU head)*
- [ ] **Q0.3** Is there a company-wide CRA programme we must align with (shared PSIRT, shared tools, legal positions)? *(corporate compliance)*
- [ ] **Q0.4** Which existing frameworks can we reuse: ISO/SAE 21434 CSMS, IEC 62443-4-1, ISO 27001, ISO 9001, a RED (EN 18031) programme? *(quality / security)*
- [ ] **Q0.5** Which legal entity places each product on the EU market (manufacturer name on the label)? *(legal)*
- [ ] **Q0.6** Which other regulations already apply to our products (RED, NIS2, Machinery, MDR, type approval, AI Act, GDPR)? *(legal / regulatory)*
- [ ] **Q0.7** What is the decision deadline for the roadmap and budget? *(BU head / finance)*

**Requirements to check**

- [ ] Sponsor and CRA lead named in writing.
- [ ] Core team: product management, engineering (hardware, firmware, software, cloud), PSIRT, quality, legal, procurement, customer support, sales/channel.
- [ ] RACI agreed (template below).
- [ ] Shared glossary: product with digital elements, manufacturer, importer, distributor, placing on the market, support period, substantial modification, actively exploited vulnerability, severe incident.
- [ ] Documents and evidence stored in one controlled place (one technical-file structure per product).

**Output:** kick-off deck, RACI, plan, and a filled stakeholder list.

### RACI template

| Activity | BU head | CRA lead | Product mgmt | Engineering | PSIRT | Legal | Procurement | Quality |
|---|---|---|---|---|---|---|---|---|
| Inventory | I | A | R | C | I | I | I | I |
| Scope and classification | A | R | C | C | I | C | I | I |
| Reporting process (Art. 14) | I | A | I | C | R | C | I | I |
| Risk assessments | I | A | C | R | C | I | I | C |
| Annex I gap and fixes | I | A | C | R | C | I | I | C |
| Supplier due diligence | I | A | I | C | C | C | R | I |
| Technical documentation | I | A | C | R | C | C | I | R |
| Conformity assessment and DoC | A | R | C | C | I | C | I | R |
| Roadmap and budget | A | R | C | C | C | I | C | I |

R = does the work, A = accountable, C = consulted, I = informed.

---

## Phase 1: Product inventory (2 to 4 weeks)

**Goal:** a complete list of everything the BU puts on the EU market, now or planned, with the facts needed to decide scope.

Fill one row per product **and per variant** (hardware revision, firmware branch, software edition) in the
[inventory template](BU-Product-Inventory-Template.csv).

**Questions to ask**

- [ ] **Q1.1** List every hardware product, firmware image, software product, mobile app, desktop tool, SDK, plug-in and cloud service the BU sells or gives away in the EU. *(product management)*
- [ ] **Q1.2** Which products are already on the market, which are in development, and which will launch after 11 Dec 2027? *(product management)*
- [ ] **Q1.3** Which products are end-of-sale or end-of-life, and when exactly? *(product management)*
- [ ] **Q1.4** How does each product reach the EU market: direct sales, distributors, importers, OEM customers, app stores, downloads? *(sales / channel)*
- [ ] **Q1.5** Does each product connect, directly or indirectly, to a device or network (Ethernet, Wi-Fi, Bluetooth, cellular, CAN/LIN gateway, USB, NFC, cloud)? *(engineering)*
- [ ] **Q1.6** Which remote data processing (cloud back-end, app server) is needed for the product to work? *(engineering / cloud)*
- [ ] **Q1.7** Is the product sold to consumers, businesses, or as a component to other manufacturers? *(product management)*
- [ ] **Q1.8** Expected time in use by customers (years)? *(product management / service)*
- [ ] **Q1.9** Which products share a platform (same SoC, OS, BSP, firmware base, cloud)? Group them into **product families**. *(engineering)*
- [ ] **Q1.10** Annual EU volumes and revenue per product: needed to prioritise. *(finance / sales)*

**Requirements to check**

- [ ] Every row has a named product owner.
- [ ] Every row is linked to a platform/family.
- [ ] Products sold only outside the EU are marked, and you have confirmed that none reach the EU through distributors or customers.
- [ ] Software versions on the market are known (needed for reporting even before Dec 2027).

**Output:** the inventory sheet, signed off by product management.

---

## Phase 2: Scope, role and classification

**Goal:** for each product: in scope or not, which CRA role you have, which class, and therefore which conformity route.

```mermaid
flowchart TB
  A["Product in inventory"] --> B{"Product with digital elements<br/>with a data connection?"}
  B -- "no" --> OUT1["Out of CRA scope<br/>(record reasoning)"]
  B -- "yes" --> C{"Excluded by sector law?<br/>vehicles (2019/2144), medical, aviation,<br/>marine, defence, identical spare part"}
  C -- "yes" --> OUT2["Out of CRA scope<br/>(record legal basis)"]
  C -- "no" --> D{"Made or supplied in a<br/>commercial activity?"}
  D -- "no" --> OUT3["Out of scope<br/>(non-commercial FOSS)"]
  D -- "yes" --> E{"Annex IV listed?"}
  E -- "yes" --> CR["Critical:<br/>EU certificate (EUCC) where required,<br/>else Class II routes"]
  E -- "no" --> F{"Annex III Class II?"}
  F -- "yes" --> C2["Important Class II:<br/>notified body (B+C or H)"]
  F -- "no" --> G{"Annex III Class I?"}
  G -- "yes" --> C1["Important Class I:<br/>self-assessment only with cited<br/>harmonised standards, else notified body"]
  G -- "no" --> DEF["Default:<br/>self-assessment (Module A)"]
```

**Questions to ask**

- [ ] **Q2.1** For each product: does it meet the definition of a product with digital elements with a data connection? Write the reasoning. *(CRA lead + engineering)*
- [ ] **Q2.2** Is it fully covered by an excluding law (vehicle type approval 2019/2144, MDR/IVDR, aviation, marine, defence)? If the vehicle is excluded, is **this** product sold separately (aftermarket, spare that is not identical, accessory, charger, diagnostic tool)? *(legal)*
- [ ] **Q2.3** Is it a **spare part** identical to the original, made to the same specification? *(engineering / legal)*
- [ ] **Q2.4** What is our **role**: manufacturer, importer, distributor, or open-source software steward? Do we rebrand someone else's product (then we are the manufacturer)? *(legal)*
- [ ] **Q2.5** Does its **core functionality** match an Annex III Class I category (e.g. identity/access management software, browsers, password managers, VPN, network management, SIEM, boot managers, PKI, network interfaces, OS, routers/modems/switches, MCUs and MPUs with security functions, ASICs/FPGAs with security functions, smart-home security devices, connected toys, wearables)? *(CRA lead)*
- [ ] **Q2.6** Does it match an Annex III Class II category (e.g. hypervisors and container runtimes, firewalls, IDS/IPS, tamper-resistant MCUs/MPUs)? *(CRA lead)*
- [ ] **Q2.7** Does it match Annex IV critical (hardware devices with security boxes, smart-meter gateways, smartcards and secure elements)? *(CRA lead)*
- [ ] **Q2.8** Does the Commission's implementing act describing the Annex III/IV categories change any decision? *(legal)*
- [ ] **Q2.9** Is the product only a **component** of a product made by our customer? (It is still in scope when placed on the market separately.) *(product management)*
- [ ] **Q2.10** Will any product be **substantially modified** after 11 Dec 2027 (making it a new product)? *(product management)*

**Requirements to check**

- [ ] Every in-scope / out-of-scope decision has written reasoning and the article it relies on.
- [ ] Classification is based on **core functionality**, not on marketing names.
- [ ] Legal has signed off on borderline cases.
- [ ] The conformity route per product is recorded: Module A, B+C, H, or EUCC.
- [ ] The number of products needing a **notified body** is known: start talking to bodies now (capacity will be short in 2027).

**Output:** the scope-and-class columns filled in the inventory, and a one-page summary for the sponsor
(counts per class and route).

---

## Phase 3: Reporting readiness (do this first: it is already a legal duty)

**Goal:** the BU can meet Article 14 today, for **every product already on the EU market**, including old ones.

**Questions to ask**

- [ ] **Q3.1** Is the company registered on the **ENISA Single Reporting Platform**, and who in this BU has access? *(PSIRT)*
- [ ] **Q3.2** Which CSIRT is our coordinator (Member State of our main EU establishment)? *(legal / PSIRT)*
- [ ] **Q3.3** How do we learn that a vulnerability is **actively exploited**: threat intelligence, customer reports, CISA KEV, vendor advisories, our own monitoring? *(PSIRT)*
- [ ] **Q3.4** Who decides that we are "aware" (a reasonable degree of certainty after an initial assessment), and who is their backup at night and at weekends? *(PSIRT lead)*
- [ ] **Q3.5** Who presses **submit** for the 24 h early warning, the 72 h notification and the final report (14 days after a fix for vulnerabilities, 1 month for severe incidents)? *(PSIRT lead)*
- [ ] **Q3.6** Can we tell, within hours, **which of our products and versions** contain an affected component? (This needs SBOMs.) *(engineering)*
- [ ] **Q3.7** How do we inform **affected users**, and in which format? *(PSIRT / support)*
- [ ] **Q3.8** Do we also need to report the same event under NIS2, GDPR or other laws? Who coordinates? *(legal)*
- [ ] **Q3.9** When did we last run a drill, from detection to submitting a report? *(PSIRT)*

**Requirements to check**

- [ ] Written procedure with decision criteria and a decision log template.
- [ ] 24/7 on-call roster covering the decision and the submission.
- [ ] SRP accounts tested; fallback procedure known.
- [ ] Pre-filled templates per product family.
- [ ] SBOM-based "are we affected?" query works for products on the market.
- [ ] A drill completed and lessons recorded.

**Output:** a reporting procedure, roster, templates and drill report. **Target: done within weeks, not months.**

---

## Phase 4: BU process gap assessment

**Goal:** check the processes that every product relies on. Fix these once for the whole BU.

| Area | Questions to ask | Requirement to check (CRA reference) |
|---|---|---|
| Secure development | **Q4.1** Do we follow a documented secure development lifecycle (IEC 62443-4-1, ISO/SAE 21434, NIST SSDF) on all teams? | Products designed, developed and produced to an appropriate security level (Annex I Part I(1)) |
| Risk assessment | **Q4.2** Do we have a standard method and template (TARA / IEC 62443-3-2 / EN 40000-1-2) that addresses each Annex I item? | Documented risk assessment, kept up to date (Art. 13(2)–(3)) |
| Vulnerability handling | **Q4.3** Is there a PSIRT with a published CVD policy, contact address, `security.txt`, advisories (CSAF) and VEX? | Annex I Part II(4)–(6) |
| SBOM | **Q4.4** Is an SPDX/CycloneDX SBOM generated automatically for every release of every product? | Annex I Part II(1); Annex VII |
| Security testing | **Q4.5** Is there regular security testing (SAST, dependency scanning, fuzzing, pen tests) before each release? | Annex I Part I(2)(a), Part II(3) |
| Updates | **Q4.6** Can every product receive signed security updates, separate from feature updates where feasible, free of charge? | Annex I Part I(2)(c), Part II(2), (7), (8) |
| Support period | **Q4.7** Is there a BU policy for setting the support period (≥ 5 years) and showing its end date at purchase? | Art. 13(8), 13(19) |
| Update availability | **Q4.8** Can we keep every security update downloadable for 10 years? | Art. 13(9) |
| Documentation | **Q4.9** Is there a technical-file template matching Annex VII, and user-information templates matching Annex II? | Annex II, VII; Art. 13(13) (keep for 10 years) |
| Change control | **Q4.10** Does release management include a **substantial modification** check for feature updates? | Art. 3(30), Commission guidance ch. 4 |
| Conformity and labelling | **Q4.11** Can we produce an EU declaration of conformity and CE marking for software-only products too? | Art. 28–30; Annex V/VI |
| Market surveillance | **Q4.12** Who answers a reasoned request from a market surveillance authority, and how quickly can we hand over the technical file and SBOM? | Art. 13(22), Art. 53 |
| Competence | **Q4.13** Have engineers, product managers and support staff been trained on the CRA? | Good practice; needed to run the processes above |
| Tools | **Q4.14** Do we have tooling for SBOM, vulnerability monitoring, advisories and evidence storage that covers all product families? | Supports all of the above |

- [ ] **Q4.1** Do we follow a documented secure development lifecycle on all teams? *(quality / security)*
- [ ] **Q4.2** Do we have a standard risk-assessment method and template covering every Annex I item? *(security)*
- [ ] **Q4.3** Is there a PSIRT with CVD policy, contact address, security.txt, CSAF advisories and VEX? *(PSIRT)*
- [ ] **Q4.4** Is an SPDX/CycloneDX SBOM generated automatically for every release of every product? *(engineering / DevOps)*
- [ ] **Q4.5** Is there regular security testing (SAST, SCA, fuzzing, pen tests) before each release? *(engineering)*
- [ ] **Q4.6** Can every product receive signed, free security updates, separate from feature updates where feasible? *(engineering)*
- [ ] **Q4.7** Is there a policy for setting the support period (≥ 5 years) and showing its end date at purchase? *(product management)*
- [ ] **Q4.8** Can we keep every security update available for 10 years? *(IT / DevOps)*
- [ ] **Q4.9** Do we have Annex VII technical-file and Annex II user-information templates? *(quality)*
- [ ] **Q4.10** Does release management include a substantial-modification check? *(product management / engineering)*
- [ ] **Q4.11** Can we produce an EU declaration of conformity and CE marking, including for software-only products? *(quality / legal)*
- [ ] **Q4.12** Who answers a market surveillance request, and how fast can we hand over the technical file and SBOM? *(quality / legal)*
- [ ] **Q4.13** Have engineering, product and support staff been trained on the CRA? *(HR / CRA lead)*
- [ ] **Q4.14** Do our tools cover SBOM, vulnerability monitoring, advisories and evidence storage for all families? *(engineering / IT)*

**Score each area** 0 to 3: 0 = none, 1 = ad hoc, 2 = defined but not everywhere, 3 = in place with evidence.
Anything below 2 goes onto the roadmap.

**Output:** a BU process maturity table with the gaps and owners.

---

## Phase 5: Product gap assessment (per product family)

**Goal:** for each family (then each variant), check the 13 Annex I Part I requirements and record the gap.
Assess a **family once** and note only the differences per variant. This saves most of the effort in a large BU.

**Questions to ask, for each family**

- [ ] **Q5.1** Is there a current risk assessment for this family, and does it address each Annex I item? *(engineering lead)*
- [ ] **Q5.2** (a) Do we scan for known exploitable vulnerabilities before release, and are any open now? *(engineering)*
- [ ] **Q5.3** (b) Secure by default: unique or user-set credentials, debug locked, unused services off, reset to a secure state? *(engineering)*
- [ ] **Q5.4** (c) Security updates: signed, automatic by default with opt-out, user notified, postponable? *(engineering)*
- [ ] **Q5.5** (d) Authentication and access control on every interface (local, network, debug, service)? *(engineering)*
- [ ] **Q5.6** (e) Confidentiality: encryption at rest and in transit; where are keys stored (HSM, TEE, secure element)? *(engineering)*
- [ ] **Q5.7** (f) Integrity: secure boot, signed firmware and configuration, message authentication? *(engineering)*
- [ ] **Q5.8** (g) Data minimisation: what personal or other data is collected, and is it all needed? *(engineering / privacy)*
- [ ] **Q5.9** (h) Availability: resilience to denial of service, safe degraded mode? *(engineering)*
- [ ] **Q5.10** (i) Impact on other devices and networks: rate limits, no flooding? *(engineering)*
- [ ] **Q5.11** (j) Attack surface: open ports, debug shells, unused interfaces, image size? *(engineering)*
- [ ] **Q5.12** (k) Exploit mitigations: isolation, least privilege, MPU/MMU, stack protection, ASLR? *(engineering)*
- [ ] **Q5.13** (l) Security logging and monitoring, with user opt-out? *(engineering)*
- [ ] **Q5.14** (m) Secure removal of all data and settings; secure data transfer? *(engineering)*
- [ ] **Q5.15** Is the hardware **able** to support the fixes (secure boot, crypto acceleration, key storage, flash for A/B updates), or is a redesign needed? *(hardware lead)*
- [ ] **Q5.16** What is the remaining upstream support for the OS, BSP, RTOS and main libraries, compared with the support period we must offer? *(software lead)*
- [ ] **Q5.17** Which existing evidence can be reused (IEC 62443-4-2 certificate, SESIP, PSA, Common Criteria, EN 18031 test report, pen-test reports)? *(quality)*

**Gap score per family:** for each of the 13 items (a–m) mark **Met / Partial / Not met / N/A (with reason)**.

| Gap level | Meaning | Typical action |
|---|---|---|
| Green | All items met or partial with a fix planned in firmware/software | Document and test |
| Amber | Several items not met, but fixable in software/firmware | Engineering backlog before Dec 2027 |
| Red | Hardware cannot support a requirement (no secure boot, no key storage, no update path) | Redesign, replace, or **stop selling in the EU before 11 Dec 2027** |

**Output:** a family-by-family gap table, linked to the [per-product checklist](03-Checklist.md) sections 3 and 4. For the expected evidence per requirement, use [Requirements and expectations](06-Requirements-and-Expectations.md) rows R01–R22.

---

## Phase 6: Supply chain and open source

**Questions to ask**

- [ ] **Q6.1** Which suppliers provide software or firmware in our products (SoC BSPs, RTOS, stacks, crypto, modems, cloud SDKs)? *(procurement / engineering)*
- [ ] **Q6.2** Does each supplier provide an SBOM, a PSIRT contact, advisories, a CVD policy and a committed support period? *(procurement)*
- [ ] **Q6.3** Do our contracts require security updates for our whole support period, plus notification of vulnerabilities within agreed times? *(procurement / legal)*
- [ ] **Q6.4** Which open-source components do we use, are they maintained, and is there an open-source software steward? *(engineering)*
- [ ] **Q6.5** Who reports vulnerabilities we find in components to their maintainers (Art. 13(6)), and do we share fixes upstream? *(PSIRT)*
- [ ] **Q6.6** Which components reach end of support before our products do? What is the plan (upgrade, extended maintenance, own backports)? *(software lead)*
- [ ] **Q6.7** For hardware security parts (MCU, secure element, TPM, HSM), which certifications and security advisories does the vendor publish? *(hardware lead)*

**Requirements to check**

- [ ] Supplier list with a CRA readiness rating.
- [ ] CRA clauses added to new and renewed contracts.
- [ ] Open-source selection criteria written down and applied (activity, security policy, known CVEs).
- [ ] An upstream-reporting procedure is in place.

**Output:** a supplier and open-source risk register, plus a list of contract changes.

---

## Phase 7: Prioritise, budget and roadmap

**Questions to ask**

- [ ] **Q7.1** Which products will still be **placed on the market** after 11 Dec 2027, and which can be phased out before then? *(BU head / product management)*
- [ ] **Q7.2** For each Red/Amber family: fix, redesign, replace, or exit the EU market? *(BU head)*
- [ ] **Q7.3** How much effort (person-months) and cost does each fix take, including notified-body fees and testing? *(engineering / finance)*
- [ ] **Q7.4** What does the support period cost per product per year (monitoring, backports, testing, releases, hosting updates for 10 years)? *(finance / engineering)*
- [ ] **Q7.5** Which notified body will we use, and when are the slots? *(quality)*
- [ ] **Q7.6** Should pricing or contracts change to reflect the support costs? *(product management / sales)*
- [ ] **Q7.7** Which risks will we accept and document, and who signs that off? *(BU head)*

**Prioritise by:** (1) legal exposure (reporting gaps first), (2) class (Class II and critical, then Class I), (3) EU
revenue and volume, (4) effort (a fix in a shared platform fixes many products), (5) launch dates.

**Roadmap (a typical shape from Dec 2026):**

| Window | Focus |
|---|---|
| Now to Feb 2027 | Phases 0 to 3 done; reporting proven; inventory and classification signed off; notified-body contact made |
| Feb to Apr 2027 | Phases 4 to 6 done; BU processes defined; product-family gaps scored; supplier actions started |
| Apr to Sep 2027 | Engineering fixes on shared platforms first; technical files built; notified-body assessments for Class I/II |
| Sep to Nov 2027 | Final testing, DoC and CE marking, user information, support-period dates published |
| 11 Dec 2027 | Only compliant products placed on the market from this date |

**Output:** an approved roadmap, budget, and product decisions (including any EU exits).

---

## Phase 8: Execute and track

**Requirements to check, per product**

- [ ] Per-product [checklist](03-Checklist.md) items are being closed, with evidence linked.
- [ ] Technical file complete (Annex VII), including the risk assessment, SBOM, test reports and support period.
- [ ] Conformity assessment done by the right route; certificate from the notified body if needed.
- [ ] EU declaration of conformity signed; CE marking applied; user information (Annex II) published.
- [ ] Support-period end date shown at the point of sale.

**BU dashboard** (update monthly for the sponsor):

| Metric | Target |
|---|---|
| Products classified / total in scope | 100 % by Feb 2027 |
| Reporting drill passed | yes, every 6 months |
| Families with gap score done | 100 % by Apr 2027 |
| SBOM automated for releases | 100 % of families |
| Red families with a decision | 100 % by Apr 2027 |
| Technical files complete | 100 % of products to be placed after Dec 2027, by Nov 2027 |
| Notified-body assessments booked / needed | 100 % by mid-2027 |
| Open critical/high vulnerabilities older than policy | 0 |

---

## Phase 9: Steady state (after 11 Dec 2027)

- [ ] **Q9.1** Is every product monitored for new vulnerabilities in its components for the whole support period? *(PSIRT)*
- [ ] **Q9.2** Are risk assessments reviewed after major changes and when new threats appear? *(engineering)*
- [ ] **Q9.3** Is a substantial-modification check done for each feature release? *(product management)*
- [ ] **Q9.4** Are end-of-support notices sent to users in time? *(product management / support)*
- [ ] **Q9.5** Is the reporting drill repeated, and does a yearly internal audit of the CRA processes happen? *(quality)*
- [ ] **Q9.6** Are new products started with the CRA requirements from the first design review (security by design)? *(engineering)*

---

## Red flags to escalate immediately

| Finding | Why | Escalate to |
|---|---|---|
| No one can submit a report on the ENISA SRP today | Article 14 has applied since 11 Sep 2026 | BU head, PSIRT |
| Products on the market with no SBOM and no component list | You cannot tell if you are affected within 24 h | Engineering head |
| Hardware without secure boot, key storage or an update path, still to be sold after Dec 2027 | May be impossible to meet Annex I without redesign | BU head |
| A Class I/II product with no notified-body contact | Queues in 2027 | Quality, BU head |
| OS/BSP support ends years before the support period would | Unfunded maintenance cost | Engineering, finance |
| Shared default passwords or open debug in shipped products | Clear Annex I breach; often also an active risk today | Engineering, PSIRT |
| Supplier refuses to give advisories or support commitments | Due diligence (Art. 13(5)) at risk | Procurement, legal |

## Related

- [Per-product checklist (87 items)](03-Checklist.md) · [What to implement](01-Implementation.md) · [8 key challenges and industry views](04-Key-Challenges-Industry-View.md) · [FAQ](02-FAQ.md)
- Regulation (EU) 2024/2847: https://eur-lex.europa.eu/eli/reg/2024/2847/oj
- Commission guidance (OJ C/2026/6013): https://eur-lex.europa.eu/eli/C/2026/6013
- ENISA Single Reporting Platform: https://www.enisa.europa.eu/cra-srp/
