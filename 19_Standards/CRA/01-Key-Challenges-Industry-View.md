# CRA: the 8 challenges teams underestimate, and what vendors and experts say

> [!WARNING]
> **Heads-up: how this content was made.** This page was researched and written **with the help of Claude** (Anthropic's AI assistant) in **December 2026**. Statements from vendors, law firms and other organisations are **paraphrased**, not quoted; follow the links for their exact words. It is not legal advice. The Commission guidance is non-binding, and courts and market-surveillance authorities have the final say.

[← CRA checklist](README.md) · Background: [20_Regulatory/CRA](../../20_Regulatory/CRA/README.md)

## 1. The challenges at a glance

| # | Challenge | Why it bites | What to do now | Checklist items |
|---|---|---|---|---|
| 1 | **Reporting started before the product rules** | Article 14 reporting has applied since **11 Sep 2026**; the product requirements and CE marking only from **11 Dec 2027**. Many teams planned only for 2027. Reporting also covers products already on the market, and continues after support ends. | Register on the ENISA SRP, name the coordinator CSIRT, run a drill. | 5.1–5.10 |
| 2 | **"Actively exploited" needs an internal definition and evidence** | The 24 h clock starts at "awareness": when, after an initial assessment, you have a **reasonable degree of certainty** that exploitation is real. Someone must decide that, and someone must press "submit". | Write the decision rule (what counts as reliable evidence), and name the decider, a backup and the submitter. Keep a decision log. | 5.3, 5.4, 5.7, 5.8 |
| 3 | **Notified-body capacity will be tight** | Class I products without cited harmonised standards, and all Class II products, need a third party. The notified-body framework has only applied since **11 Jun 2026**, designations take months, and 2027 demand will peak. | Classify now; if a notified body is likely, contact one in **early 2027**; prepare documentation as if for self-assessment either way. | 0.5, 8.1–8.3 |
| 4 | **Harmonised standards are late** | EN 40000-1-1 and -1-2 were published in Nov 2026, but **EN 40000-1-3 (vulnerability handling) missed its Nov 2026 deadline**, and **no** CRA standard is cited in the Official Journal yet, so there is no presumption of conformity. | Show conformity **directly against each Annex I requirement**, using existing standards as evidence (IEC 62443-4-1/-4-2, EN 18031, ETSI EN 303 645, ISO/SAE 21434, ISO/IEC 29147/30111). | 2.2, 3.15, 7.6 |
| 5 | **A support period of 5+ years drives cost** | Five years is a **floor**: longer if users keep the product longer (routers, OS, industrial, automotive aftermarket). Upstream support is often shorter than that: a mainline kernel LTS now typically gets about 2 years (the Civil Infrastructure Platform's SLTS kernels about 10), a Yocto LTS about 4 years, Android releases a few years of security bulletins, and some vendor SDKs about 30 months. Check each one's current policy. | Choose platform versions by **remaining** support life; budget backporting or buy extended maintenance; write vendor support into contracts. | 6.1–6.5, 10.2 |
| 6 | **The SBOM belongs in the technical file even if not published** | The CRA does **not** require a public SBOM, but it must be in the technical documentation and handed to market surveillance **on a reasoned request**. A hand-made SBOM goes stale with the next build. | Generate SPDX/CycloneDX **from the build** (Yocto `create-spdx`, Zephyr `west spdx`, Syft for containers), per release and per hardware variant; archive it with the release. Check it against BSI TR-03183-2. | 4.1, 7.3 |
| 7 | **Big OTA feature updates may be a "substantial modification"** | A substantially modified product counts as **newly placed on the market**. The test is the **risk effect**, not the size of the change. Security fixes normally don't count, but adding remote connectivity can. | Add a "substantial modification check" to the release process for every feature OTA: new interfaces? new attack scenarios? higher impact? Record the decision. | 0.8, 2.4 |
| 8 | **Component due diligence and upstream reporting** | You answer for every third-party and open-source part (Art. 13(5)). If you find a vulnerability in a component, you must report it to its maintainer (Art. 13(6)). If an actively exploited vulnerability is in a third-party component, **you**, as the final manufacturer, report it. | Component selection criteria, supplier CRA clauses, an upstream-reporting procedure, and fixes shared back. | 4.10, 10.1–10.5 |

```mermaid
timeline
    title Why the order matters
    11 Jun 2026 : Notified-body rules apply, but few or no bodies designated yet
    11 Sep 2026 : Reporting (Art. 14) live: challenges 1, 2 and 8 already apply
    Nov 2026 : EN 40000-1-1 and -1-2 published, -1-3 late: challenge 4
    2027 : Notified-body queue and support-period planning: challenges 3, 5, 6 and 7
    11 Dec 2027 : Annex I, conformity assessment, CE marking
```

---

## 2. What vendors and experts say, challenge by challenge

Paraphrased, with links. "Vendor" here includes chip makers, OS and maintenance vendors, open-source
foundations, a testing lab, national authorities and law firms, so you can compare viewpoints.

### Challenge 1: reporting before the product rules

| Who | What they say (paraphrased) | Source |
|---|---|---|
| **ENISA** | The Single Reporting Platform went live on 11 Sep 2026, when the Article 14 obligations started; the main Annex I obligations follow on 11 Dec 2027. | [ENISA SRP launch](https://www.enisa.europa.eu/news/the-cra-single-reporting-platform-is-launched) |
| **NCSC Ireland** (national CSIRT) | Reporting began more than a year before the full technical rules, and only notifications submitted through the SRP satisfy the legal duty. | [ncsc.gov.ie/cra](https://ncsc.gov.ie/cra/) |
| **Cloud Security Alliance** | Manufacturers without a process should treat 11 Sep 2026 as a deadline already missed, not one still approaching. | [CSA research note, Sep 2026](https://labs.cloudsecurityalliance.org/wp-content/uploads/2026/09/CSA_research_note_cra_srp_launch_20260914-csa-styled.pdf) |
| **Linux Foundation Research** (2026 survey) | Two-thirds of respondents were still unfamiliar with the CRA, and only about a third correctly named December 2027 as the full compliance date. | [LF: CRA readiness 2025 vs 2026](https://www.linuxfoundation.org/blog/the-cra-readiness-reality-what-changed-and-what-didnt-between-2025-and-2026) |
| **Addleshaw Goddard** (law firm) | Commission guidance confirms reporting continues after a product's support has ended, unlike vulnerability handling. | [Addleshaw Goddard](https://www.addleshawgoddard.com/en/insights/insights-briefings/2026/technology/cra-reporting-obligations-is-your-organisation-ready-for-11-september/) |
| **NXP** (chip vendor) | Published "CRA reporting starts today" guidance for customers: first confirm responsibilities and escalation paths, and align with suppliers' PSIRTs. | [NXP PSIRT blog](https://www.nxp.com/company/about-nxp/smarter-world-blog/BL-CRA-NXP-PSIRT-SUPPORTS-VULNERABILITY) |

### Challenge 2: defining "actively exploited" and who submits

| Who | What they say (paraphrased) | Source |
|---|---|---|
| **ENISA / the CRA definition** | An actively exploited vulnerability needs reliable evidence that a malicious actor exploited it in a system without the owner's permission. | [ENISA SRP FAQ](https://www.enisa.europa.eu/topics/product-security/single-reporting-platform-srp/frequently-asked-questions) |
| **Jones Day / Travers Smith** (law firms) | Per the Commission guidance, awareness, and so the 24 h clock, starts only once an initial assessment gives a reasonable degree of certainty. | [Jones Day](https://www.jonesday.com/en/insights/2026/07/eu-cyber-resilience-act-24hour-reporting-duties-start-september-11-2026) · [Travers Smith](https://www.traverssmith.com/knowledge/knowledge-container/the-eu-cyber-resilience-acts-vulnerability-and-incident-reporting-requirements-are-now-live/) |
| **CMS** (law firm) | The CRA separates a vulnerability, an exploitable one and an actively exploited one; only the last, backed by reliable evidence, triggers reporting. | [CMS](https://cms.law/en/bel/legal-updates/ready-respond-report-the-cyber-resilience-act-s-reporting-regime-is-here) |
| **Lewis Silkin** (law firm) | The guidance expects reports to be updated step by step as the internal investigation progresses: send the early warning, then add detail. | [Lewis Silkin](https://www.lewissilkin.com/insights/2026/07/31/eu-cyber-resilience-act-guidance-now-out-heres-what-you-need-to-know-102nfex) |
| **Microchip** (chip vendor) | Its CRA guide gives customers the same 24 h / 72 h / 14-day timeline and the "reasonable degree of certainty" awareness test. | [Microchip CRA guide, ch. 4](https://onlinedocs.microchip.com/oxy/GUID-72031DB3-5FCC-44C9-9944-75A35D247D97-en-US-1/GUID-A875D3A7-4405-4943-9224-3D9B1D046910.html) |
| **Eclipse Foundation ORC** | Aligned the "becoming aware" threshold with NIS2 and GDPR practice in its community guidance. | [Eclipse ORC list](https://www.eclipse.org/lists/open-regulatory-compliance/msg01245.html) |

### Challenge 3: notified-body capacity

| Who | What they say (paraphrased) | Source |
|---|---|---|
| **NMi** (test lab / conformity assessment) | States have only been able to notify CRA bodies since 11 Jun 2026; accreditation takes 12–18 months, so the pool will stay small well into 2027. The RED cybersecurity rollout already showed long lead times. | [NMi: capacity isn't fixed](https://nmi.nl/cra-assessment-capacity-lab-scarcity/) |
| **cyberresilienceact.eu** (independent guide) | No CRA notified bodies appeared in NANDO right after the rules applied. Advice: prepare as if for self-assessment, and queue early if you need a body. | [Notified-body rules apply](https://www.cyberresilienceact.eu/news/cra-notified-bodies-rules-apply-11-june-2026.html) |
| **STMicroelectronics** (chip vendor) | ST is targeting conformity assessment through Full Quality Assurance (Module H) for its own products. | [ST CRA hub](https://www.st.com/content/st_com/en/about/security-and-privacy/cyber-resilience-act.html) |

### Challenge 4: late harmonised standards

| Who | What they say (paraphrased) | Source |
|---|---|---|
| **European Commission** | The standardisation request covers horizontal and vertical standards; on 10 Nov 2026 it extended deadlines for vertical and some horizontal standards. | [Commission: CRA standardisation](https://digital-strategy.ec.europa.eu/en/policies/cra-standardisation) |
| **cyberresilienceact.eu** | EN 40000-1-1 and -1-2 were ratified and published in Nov 2026; EN 40000-1-3 stayed a final draft past 30 Nov 2026; no CRA standard is cited yet. The Commission can adopt common specifications if standards stay late (Art. 27). | [EN 40000-1-3 missed deadline](https://www.cyberresilienceact.eu/news/en-40000-1-3-vulnerability-standard-misses-30-november-2026-deadline.html) |
| **ibf solutions** (CE-marking consultants) | The EN 40000 series is the horizontal base, while product-specific standards (e.g. IEC 62443-based) are growing; the line between component and system requirements is blurring. | [ibf: standardisation status](https://www.ibf-solutions.com/en/news-and-knowledge/technical-papers-and-news-on-ce-marking/current-status-of-standardisation-for-the-cyber-resilience-act) |
| **ST / NXP** (chip vendors) | Point to existing certifications as evidence: ST cites SESIP (EN 17927), PSA Certified and ISO/SAE 21434 process certification; NXP publishes per-chip application notes mapping features to CRA requirements (e.g. i.MX 93, MCX N). | [ST community](https://community.st.com/compliance-and-regulations-168/navigate-new-eu-security-regulations-with-st-solutions-154830) · [NXP CRA](https://www.nxp.com/CRA) |

### Challenge 5: support period ≥ 5 years

| Who | What they say (paraphrased) | Source |
|---|---|---|
| **Commission guidance** (via Schutzwerk, CMS) | Five years is a floor, not a default; products used for longer need longer support; a substantial modification does not automatically reset the support period. | [Schutzwerk](https://www.schutzwerk.com/en/blog/cra-guidance-2026/) · [CMS](https://cms.law/en/hun/legal-updates/eu-commission-clarifies-how-cyber-resilience-act-applies-to-software-open-source-and-cloud) |
| **TuxCare** (maintenance vendor) | Many open-source frameworks support a release for only 1–3 years, so a product can lose upstream fixes partway through its CRA support period. | [TuxCare: support period](https://tuxcare.com/blog/cra-support-period/) |
| **Canonical** (Ubuntu) | Ubuntu LTS gets 5 years of standard security maintenance; Ubuntu Pro extends it to 10, including the Universe repository. Drivers and application code remain the manufacturer's job. | [Elektor opinion piece](https://www.elektormagazine.com/articles/the-cyber-resilience-act-is-right) · [Canonical CRA](https://canonical.com/knowledge/security-and-compliance/what-is-the-eu-cyber-resilience-act) |
| **Elektor** (embedded magazine, opinion) | Ten-year hardware meets SDKs supported for about 30 months; the fixed cost of triage and backporting adds up to engineer-years before any patch is written. | [Elektor: Ten-Year Hardware, Thirty-Month SDKs](https://www.elektormagazine.com/articles/opinion/) |
| **ST / Microchip** (chip vendors) | ST lists "support period of at least 5 years after the last sale, security updates for at least 10 years" in its CRA guidance; Microchip says support runs at least 5 years after the last unit is made available. | [ST CRA hub](https://www.st.com/content/st_com/en/about/security-and-privacy/cyber-resilience-act.html) · [Microchip CRA guide](https://onlinedocs.microchip.com/oxy/GUID-72031DB3-5FCC-44C9-9944-75A35D247D97-en-US-1/GUID-6B1E3927-8566-4372-AE38-0BDCE129E393.html) |

> **Note:** vendors phrase the start of the 5 years differently ("after last sale", "after the last unit is made available"). Read Art. 13(8) and the Commission guidance (section 5) for your own case.

### Challenge 6: SBOM in the technical file, generated from the build

| Who | What they say (paraphrased) | Source |
|---|---|---|
| **CRA Recital 77 / Annex VII** | Manufacturers are not obliged to publish the SBOM; market surveillance can request it on a reasoned request. | [Anchore summary](https://anchore.com/sbom/eu-cra/) · [EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/2847/oj) |
| **BSI (Germany)** | TR-03183-2 is the most concrete public reference for CRA-grade SBOM content (fields, formats, depth). | [FOSSA on TR-03183-2](https://fossa.com/blog/sbom-requirements-cra-cyber-resilience-act) |
| **Yocto Project** (Joshua Watt, Garmin, OSS NA 2026) | Yocto produces SPDX SBOMs automatically as build artefacts and covers most TR-03183 fields; the Yocto 6.0 LTS release reworked SBOM support with the CRA in mind. | [Talk slides](https://hosted-files.sched.co/osselcna2026/56/OSS-NA%20Complying%20with%20CRA%20SBoM%20Requirements%20using%20the%20Yocto%20Project.pdf) |
| **Linux Foundation Research** | Only about a third of organisations produce SBOMs for all products, unchanged from the year before. | [LF readiness blog](https://www.linuxfoundation.org/blog/the-cra-readiness-reality-what-changed-and-what-didnt-between-2025-and-2026) |
| **Microchip** | Not all technical documentation must be public, but it should be ready for a market inspection. | [Microchip CRA guide, ch. 5](https://onlinedocs.microchip.com/oxy/GUID-72031DB3-5FCC-44C9-9944-75A35D247D97-en-US-1/GUID-8D64F8C6-E072-40DB-A752-8314BD73E06D.html) |

### Challenge 7: substantial modification through OTA

| Who | What they say (paraphrased) | Source |
|---|---|---|
| **Commission guidance** (via CMS) | For software, the question is whether an update adds new or increased risks that the risk assessment didn't foresee; the size of the change doesn't matter. Even a "remember me" login feature can qualify; security updates usually don't. | [CMS](https://cms.law/en/hun/legal-updates/eu-commission-clarifies-how-cyber-resilience-act-applies-to-software-open-source-and-cloud) |
| **Addleshaw Goddard** | The final guidance adds that even a security update can be substantial if it changes the intended purpose, or the product's boundaries or dependency structure, beyond the risk assessment. Adding remote connectivity is a typical example. | [Final guidance](https://www.addleshawgoddard.com/en/insights/insights-briefings/2026/technology/eu-cyber-resilience-act-european-commission-finalises-guidance/) · [Draft guidance](https://www.addleshawgoddard.com/en/insights/insights-briefings/2026/technology/eu-cyber-resilience-act-european-commission-publishes-draft-guidance-clarify-key-obligations/) |
| **Schutzwerk** (security consultancy) | Version numbers and lines of code don't settle the question; the effect on risk does. Document the decision for each release, including the manufacturer's own OTA service. | [Schutzwerk](https://www.schutzwerk.com/en/blog/cra-guidance-2026/) |
| **Linklaters** (law firm) | If a change is substantial, the product is treated as newly placed on the market, and whoever makes or commissions the change becomes its manufacturer. | [Linklaters](https://techinsights.linklaters.com/post/102mmlo/eu-cyber-resilience-act-commission-issues-first-draft-guidance-10-key-points-y) |

### Challenge 8: component due diligence and upstream reporting

| Who | What they say (paraphrased) | Source |
|---|---|---|
| **NCSC Ireland / Addleshaw Goddard** | If an actively exploited vulnerability is in a third-party component, the final product's manufacturer must report it once it confirms its product is affected. | [NCSC IE](https://ncsc.gov.ie/cra/) · [Addleshaw Goddard](https://www.addleshawgoddard.com/en/insights/insights-briefings/2026/technology/cra-reporting-obligations-is-your-organisation-ready-for-11-september/) |
| **Linux Foundation** (2026 report) | "Consume and forget" doesn't fit the CRA's due-diligence duty; half of organisations still rely passively on upstream for fixes, and CVEs in open-source projects rose sharply in 2026. | [LF 2026 report (PDF)](https://www.linuxfoundation.org/hubfs/Research%20Reports/lfr_2026_cra_awareness_report_060826.pdf) |
| **Nokia OSPO** (via Linux Foundation) | Teams contacting upstream maintainers separately duplicates work and burdens communities; Nokia turned its component selection criteria into an automated CRA due-diligence programme. | [LF: how OSPOs prepare](https://www.linuxfoundation.org/blog/how-ospos-are-preparing-organizations-for-the-eu-cyber-resilience-act) |
| **Eclipse Foundation ORC** | Working on how manufacturers can do Art. 13(5) due diligence together with open-source communities; projects publishing their security policies makes downstream due diligence easier. | [Eclipse newsroom](https://newsroom.eclipse.org/node/43445) · [ORC list](https://www.eclipse.org/lists/open-regulatory-compliance/msg01309.html) |
| **OpenSSF** | Offers a stewards obligations checklist (Art. 24), a stewards playbook and a free CRA course (LFEL1001); the Linux Foundation offers to act as steward for projects without one. | [OpenSSF stewards](https://policy.openssf.org/CRA/openssf-as-stewards.html) |
| **Zephyr Project** | Its CRA page asks product makers to monitor vulnerabilities for the support period and report actively exploited ones, even after support ends. | [Zephyr CRA docs](https://docs.zephyrproject.org/latest/security/standards/cyber-resilience-act.html) |
| **Bootlin** (embedded Linux) | Even a closed-source app is a manufacturer under the CRA and is responsible for vulnerabilities in its dependencies. | [Bootlin](https://bootlin.com/blog/cyber-resilience-act-cra-obligations-for-manufacturers/) |

## 3. Where the views agree and differ

| Topic | Broad agreement | Where views differ or are still open |
|---|---|---|
| Timing | Reporting is live; Annex I applies from Dec 2027 | How strictly authorities will enforce reporting in the first months |
| "Awareness" | Clock starts after an initial assessment gives reasonable certainty | How long an "initial assessment" may reasonably take |
| Standards | Use existing standards as evidence now | When EN 40000-1-3 and vertical standards will be cited; whether common specifications will be needed |
| Notified bodies | Capacity will be short in 2027 | How many bodies will be designated, and how fast |
| Support period | 5 years is a minimum; longer for long-lived products | When the clock starts in practice (vendors phrase it differently) |
| SBOM | Required in the technical file, not public; machine-readable; build-generated | Exact depth and fields (EN 40000-1-3 and BSI TR-03183-2 go further than the minimum) |
| Substantial modification | Judged by risk effect, case by case | Edge cases where security updates change the product boundary |
| Open source | Manufacturers carry the due-diligence duty; stewards have lighter duties | Who exactly counts as a steward; funding of upstream maintenance |

## Sources (official)

- Regulation (EU) 2024/2847: https://eur-lex.europa.eu/eli/reg/2024/2847/oj
- Commission guidance on applying the CRA (27 Jul 2026; OJ C/2026/6013): https://eur-lex.europa.eu/eli/C/2026/6013 · announcement: https://digital-strategy.ec.europa.eu/en/library/commission-publishes-new-guidance-support-timely-cyber-resilience-act-implementation
- Commission, CRA reporting: https://digital-strategy.ec.europa.eu/en/policies/cra-reporting
- ENISA SRP and FAQ: https://www.enisa.europa.eu/cra-srp/
