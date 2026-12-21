# CRA compliance checklist: Cyber Resilience Act, Regulation (EU) 2024/2847

> [!WARNING]
> **Heads-up: how this content was made.** This checklist was written **with the help of Claude** (Anthropic's AI assistant) in **December 2026**. It paraphrases the regulation and is an engineering aid, **not legal advice**. Check every item against the official text (EUR-Lex) and the Commission guidance, and involve your legal/compliance team. Harmonised standards are named only; buy them from CEN/CENELEC or your national body.

[← CRA](README.md) · [What to implement](01-Implementation.md) · [FAQ](02-FAQ.md) · [8 key challenges and industry views](04-Key-Challenges-Industry-View.md) · [Business-unit assessment](05-Business-Unit-Assessment.md) · [Requirements and expectations](06-Requirements-and-Expectations.md) · Standards used as evidence: [19_Standards](../../19_Standards/README.md)

Use the checklist below as a working copy for one product. Tick items in your fork. For a team, import
**[CRA-Checklist.csv](CRA-Checklist.csv)** (the same 87 items with owner, status, due date and evidence columns)
into Excel or Google Sheets.

## The 8 things teams underestimate

Details, plus what chip vendors, open-source foundations, labs, authorities and law firms say about each:
**[04-Key-Challenges-Industry-View.md](04-Key-Challenges-Industry-View.md)**

| # | Challenge | Do this | Items |
|---|---|---|---|
| 1 | Reporting started (11 Sep 2026) before the product rules (11 Dec 2027) | Register on the ENISA SRP, run a drill | 5.x |
| 2 | "Actively exploited" needs an internal definition and evidence | Name who declares it and who submits within 24 h; keep a decision log | 5.3–5.8 |
| 3 | Notified-body capacity tight in 2027 (Class I/II) | Classify now, contact a body early in 2027 | 8.1–8.3 |
| 4 | Harmonised standards late (EN 40000-1-3 missed Nov 2026) | Show conformity directly against Annex I, using existing standards as evidence | 2.2, 3.15 |
| 5 | Support period ≥ 5 years drives cost | Plan kernel/Yocto/Android/BSP maintenance for the whole period | 6.x, 10.2 |
| 6 | SBOM required in the technical file (not public) | Generate it from the build for every release | 4.1, 7.3 |
| 7 | Big OTA feature updates may be a substantial modification | Add a risk-based check to every feature release | 0.8, 2.4 |
| 8 | Component due diligence and upstream reporting | Supplier clauses, selection criteria, report and share fixes upstream | 4.10, 10.x |

## Where things stand (December 2026)

| Date | Milestone | Status |
|---|---|---|
| 10 Dec 2024 | CRA enters into force | done |
| 11 Jun 2026 | Rules on notified (conformity assessment) bodies apply | done |
| **11 Sep 2026** | **Reporting obligations (Art. 14) apply**; ENISA Single Reporting Platform (SRP) live | ⚠️ **already mandatory** |
| Nov 2026 | First harmonised standards published (EN 40000-1-1 vocabulary, EN 40000-1-2 risk management and lifecycle); EN 40000-1-3 (vulnerability handling) still a final draft | in progress |
| **11 Dec 2027** | **All obligations apply**: Annex I requirements, conformity assessment, CE marking | ~12 months left |

No CRA harmonised standard is cited in the Official Journal yet, so there is **no presumption of conformity**
yet. Plan your evidence so it maps onto EN 40000 / IEC 62443 / EN 18031 once they are cited.

```mermaid
flowchart LR
  A["0. Scope and<br/>classification"] --> B["1. Governance<br/>and roles"]
  B --> C["2. Risk<br/>assessment"]
  C --> D["3. Annex I Part I<br/>product security"]
  C --> E["4. Annex I Part II<br/>vulnerability handling"]
  E --> F["5. Art. 14 reporting<br/>(live now)"]
  D --> G["6. Support period<br/>and updates"]
  E --> G
  G --> H["7. Technical<br/>documentation"]
  H --> I["8. Conformity assessment,<br/>DoC, CE marking"]
  I --> J["9. On the market:<br/>monitor, report, fix"]
  K["10. Supply chain and<br/>open source"] --> C
  K --> E
```

---

## 0. Scope and classification

- [ ] **0.1** List every product (hardware, software, firmware, apps, remote data processing) you place on the EU market. *Art. 2, 3*
- [ ] **0.2** For each, decide: is it a **product with digital elements** with a data connection to a device or network? *Art. 2(1)*
- [ ] **0.3** Check exclusions. Products fully covered by sector rules are out of the CRA: vehicles under the type-approval Regulation (EU) 2019/2144 (UN R155/R156 regime), medical devices, aviation, marine equipment, defence. *Art. 2(2)–(7)*
- [ ] **0.4** Spare parts and aftermarket devices: **not excluded automatically**. A telematics unit, diagnostic dongle, charger or aftermarket ECU sold separately may be in scope. Decide product by product.
- [ ] **0.5** Classify: **default**, **important Class I** or **Class II** (Annex III), or **critical** (Annex IV). Record the reasoning.
- [ ] **0.6** Check whether the Commission's implementing regulation on the technical description of Annex III/IV categories changes your classification.
- [ ] **0.7** Identify your **role** for each product: manufacturer, importer, distributor, or open-source software steward. *Art. 3, 13, 19, 20, 24*
- [ ] **0.8** Check the "substantial modification" rule: modifying someone else's product can make **you** the manufacturer. *Art. 3(30), 21, 22*
- [ ] **0.9** Note overlaps: RED Delegated Act (until it is repealed for CRA products), NIS2, GDPR, AI Act, Machinery Regulation.

## 1. Governance and roles

- [ ] **1.1** Name an accountable owner for CRA compliance per product line.
- [ ] **1.2** Set up or confirm a **PSIRT** (product security incident response team) with 24/7 escalation.
- [ ] **1.3** Budget for the support period (5+ years of security updates per product).
- [ ] **1.4** Train engineering, PSIRT, product management and support on the CRA obligations.
- [ ] **1.5** Non-EU manufacturer: appoint an **authorised representative** in the EU if you choose to. *Art. 18*
- [ ] **1.6** Map the CRA to your existing processes: ISO/SAE 21434 CSMS, IEC 62443-4-1 SDL, ISO 27001 ISMS. Reuse their evidence.

## 2. Cybersecurity risk assessment

- [ ] **2.1** Do a documented risk assessment for each product: intended purpose, reasonably foreseeable use and misuse, operating environment, assets, threats. *Art. 13(2)–(3)*
- [ ] **2.2** For **each** Annex I Part I requirement, state whether it applies and **how** it is met, or why it does not apply.
- [ ] **2.3** Use a recognised method (TARA as in ISO/SAE 21434, IEC 62443-3-2, or the process in EN 40000-1-2).
- [ ] **2.4** Keep the risk assessment up to date during the support period, and re-run it after significant changes or new threats.
- [ ] **2.5** Include the risk assessment in the technical documentation. *Annex VII*

## 3. Annex I Part I: product security requirements

Design, build and ship the product so that it has an appropriate level of security based on the risks, and:

- [ ] **3.1 No known exploitable vulnerabilities at release.** Run an SBOM-based CVE scan and a pen test or fuzzing before release; record the results. *(a)*
- [ ] **3.2 Secure by default.** No universal default passwords (unique per device, or set at first use), debug ports locked, unused services off, and a way to reset to the original secure state. *(b)*
- [ ] **3.3 Security updates.** Signed updates, automatic installation on by default (with user opt-out where appropriate), user notification, and a way to postpone. *(c)*
- [ ] **3.4 Protection from unauthorised access.** Authentication, identity and access management on every interface; report possible unauthorised access. *(d)*
- [ ] **3.5 Confidentiality.** Encrypt relevant data at rest and in transit with state-of-the-art algorithms; keep keys in an HSM, TEE or secure element. *(e)*
- [ ] **3.6 Integrity.** Secure boot, signed firmware and configuration, message authentication; report corruption. *(f)*
- [ ] **3.7 Data minimisation.** Process only the data needed for the intended purpose. *(g)*
- [ ] **3.8 Availability of essential functions.** Resilience against denial of service; safe degraded modes. *(h)*
- [ ] **3.9 Minimise impact on other devices and networks.** Rate limits; no traffic floods. *(i)*
- [ ] **3.10 Limit attack surfaces.** Close unused ports and interfaces; remove debug shells; build a minimal image. *(j)*
- [ ] **3.11 Reduce the impact of incidents.** Exploitation mitigations: least privilege, sandboxing, MPU/MMU isolation, stack protection, ASLR. *(k)*
- [ ] **3.12 Security logging and monitoring.** Record and monitor relevant internal activity (access, changes to data and functions), with a user opt-out. *(l)*
- [ ] **3.13 Secure data removal.** Users can securely remove all data and settings (crypto-erase, factory reset that wipes keys), and transfer data securely where applicable. *(m)*
- [ ] **3.14** Keep **test evidence** for every item above: test plan, test results, tool reports.
- [ ] **3.15** Map each item to standard clauses you apply: EN 40000 series, IEC 62443-4-2, EN 18031-1/-2/-3, ETSI EN 303 645.

## 4. Annex I Part II: vulnerability handling (for the whole support period)

- [ ] **4.1 SBOM.** Machine-readable (SPDX or CycloneDX), covering at least top-level dependencies; generated in CI for every release. *(1)*
- [ ] **4.2 Remediate without delay.** Fix vulnerabilities through security updates; where technically feasible, ship security fixes separately from feature updates. *(2)*
- [ ] **4.3 Regular security testing and reviews.** Regression security tests, fuzzing in CI, periodic pen tests. *(3)*
- [ ] **4.4 Public disclosure of fixed vulnerabilities.** Advisory with description, affected products, impact, severity and remediation (CSAF; VEX for "not affected"). *(4)*
- [ ] **4.5 Coordinated vulnerability disclosure (CVD) policy.** Published and followed (ISO/IEC 29147 and 30111 practices). *(5)*
- [ ] **4.6 Contact address** for vulnerability reports: published, monitored, with `security.txt` and a PGP key or web form. *(6)*
- [ ] **4.7 Secure update distribution.** Signed packages, authenticated channel, rollback protection; automatic where applicable. *(7)*
- [ ] **4.8 Free and timely updates.** Security updates delivered without delay, **free of charge**, with an advisory to users on what to do. *(8)*
- [ ] **4.9** A single point of contact for vulnerability reporting is named in the user information. *Art. 13(17)*
- [ ] **4.10** Report vulnerabilities you find in third-party or open-source components to their maintainers, and share your fix. *Art. 13(6)*

## 5. Reporting to ENISA / CSIRT (Article 14): **mandatory since 11 Sep 2026**

- [ ] **5.1** Register your organisation on the **ENISA Single Reporting Platform** (portal.cra-srp.enisa.europa.eu) and test your log-in. *Art. 14, 16*
- [ ] **5.2** Identify your **coordinator CSIRT**: the one in the Member State of your main EU establishment, or of your authorised representative.
- [ ] **5.3** Write a procedure for deciding whether something is an **actively exploited vulnerability** or a **severe incident** affecting product security.
- [ ] **5.4** Clock for an actively exploited vulnerability:
  - **early warning within 24 h** of becoming aware;
  - **notification within 72 h**;
  - **final report within 14 days** after a corrective measure is available. *Art. 14(2)*
- [ ] **5.5** Clock for a severe incident:
  - **early warning within 24 h**;
  - **notification within 72 h**;
  - **final report within 1 month** of the notification. *Art. 14(4)*
- [ ] **5.6** Inform **affected users** (and, where needed, the public) about the vulnerability or incident and the mitigations, in a structured, machine-readable format where possible. *Art. 14(8)*
- [ ] **5.7** Pre-fill report templates: product identification, severity, exploitation status, mitigations, Member States affected.
- [ ] **5.8** Run a tabletop exercise end-to-end, from detection to the 24 h early warning, at least once a year.
- [ ] **5.9** Cover the obligation also for products **already on the market** before 11 Dec 2027 (Article 14 applies to them too).
- [ ] **5.10** Know the fallback procedure if the SRP is unavailable (published by ENISA and national CSIRTs).

## 6. Support period and updates

- [ ] **6.1** Set the **support period**: at least **5 years**, unless the product is expected to be in use for less; base it on expected use time. *Art. 13(8)*
- [ ] **6.2** Show the **end date of support** (at least month and year) clearly at the time of purchase: packaging, website, shop listing. *Art. 13(19)*
- [ ] **6.3** Keep each security update **available for at least 10 years** after its release, or for the rest of the support period if that is longer. *Art. 13(9)*
- [ ] **6.4** Plan the end-of-support communication to users.
- [ ] **6.5** For long-life products (vehicles, industrial), check the supplier contracts cover updates for the whole period (silicon vendor BSPs, RTOS, crypto libraries).

## 7. Technical documentation (Annex VII) and user information (Annex II)

- [ ] **7.1** General description of the product, intended purpose, software versions, photos or illustrations of hardware. *VII(1)*
- [ ] **7.2** Design, development and production description, including system architecture and how components interact. *VII(2)*
- [ ] **7.3** Vulnerability handling process description, including the SBOM (provide it to market surveillance on request), CVD policy and contact address, and the update distribution mechanism. *VII(2)*
- [ ] **7.4** The cybersecurity risk assessment. *VII(3)*
- [ ] **7.5** The support period and how it was decided. *VII(4)*
- [ ] **7.6** List of harmonised standards, common specifications or certification schemes applied, and solutions used where not applied. *VII(5)*
- [ ] **7.7** Test reports proving conformity with Annex I. *VII(6)*
- [ ] **7.8** Copy of the EU declaration of conformity. *VII(7)*
- [ ] **7.9** Keep the documentation (and the DoC) for **10 years** after placing on the market, or the support period if longer. *Art. 13(13)*
- [ ] **7.10** **User information (Annex II)**:
  - manufacturer name, address and contact point for vulnerability reports;
  - product identification;
  - intended purpose and security environment;
  - known risks;
  - where to find the SBOM, if you make it available to users;
  - the support end date;
  - how to install updates;
  - how to decommission securely and delete user data.
- [ ] **7.11** Product identification on the product: type, batch or serial number. Manufacturer name and contact details on the product, its packaging or an accompanying document. *Art. 13(15)–(16)*

## 8. Conformity assessment, EU declaration of conformity, CE marking

- [ ] **8.1** Pick the conformity route by class: default → Module A; Class I → Module A only with harmonised standards, else B+C or H; Class II → B+C or H; critical → EU certification. Details in the table. *Art. 32*

  | Class | Allowed routes |
  |---|---|
  | Default | **Module A**, internal control (self-assessment) |
  | Important **Class I** | Module A **only if** you fully apply harmonised standards, common specifications or a cybersecurity certification scheme; otherwise **Module B + C** (EU-type examination) or **Module H** (full quality assurance) with a notified body |
  | Important **Class II** | **Module B + C** or **Module H** (notified body), or an EU certification scheme |
  | **Critical** (Annex IV) | a European cybersecurity certificate (e.g. **EUCC**) where the Commission requires it; otherwise the Class II routes |

- [ ] **8.2** If a notified body is needed, book it early: capacity will be tight in 2027.
- [ ] **8.3** Watch for harmonised standards cited in the Official Journal (EN 40000-1-x, vertical prEN 50770 and others); until then, plan for the notified-body route if you are Class I.
- [ ] **8.4** Draw up the **EU declaration of conformity** (Annex V; simplified form per Annex VI where allowed). *Art. 28*
- [ ] **8.5** Affix the **CE marking** visibly (or on packaging or in the documentation if that is impossible), with the notified body's number where applicable. *Art. 29, 30*
- [ ] **8.6** For software sold online, show the CE marking and DoC in the download or shop page.

## 9. On the market: monitor, correct, cooperate

- [ ] **9.1** Monitor vulnerabilities in your product and its components continuously: CVE feeds, CSAF feeds from suppliers, researcher reports.
- [ ] **9.2** When the product is non-compliant: take corrective action, withdraw or recall, and inform market surveillance authorities. *Art. 13(21)*
- [ ] **9.3** Answer reasoned requests from market surveillance authorities: documentation in an easily understood language, and cooperation on risks. *Art. 13(22)*
- [ ] **9.4** If you stop operating, inform authorities and users where possible.
- [ ] **9.5** Importers and distributors: check the CE marking, DoC, documentation and contact details before selling; report non-conformity and vulnerabilities to the manufacturer. *Art. 19, 20*

## 10. Supply chain and open source

- [ ] **10.1** **Due diligence** on every third-party and open-source component: it must not compromise the product's security. *Art. 13(5)*
- [ ] **10.2** Ask suppliers for SBOM, PSIRT contact, support period, CVD policy and update commitments; put CRA clauses in contracts.
- [ ] **10.3** Track open-source components' health (maintained? security policy? known CVEs?). Prefer components with an **open-source software steward**. *Art. 24*
- [ ] **10.4** Hardware and silicon: get the vendor's security advisories (for example, Qualcomm, NXP and Infineon bulletins) into your monitoring.
- [ ] **10.5** If you contribute fixes upstream, follow the project's disclosure process.

## 11. Quick self-score

Count your ticks per section and fill in this table to see where to start:

| Section | Items | Done | % |
|---|---|---|---|
| 0 Scope | 9 | | |
| 1 Governance | 6 | | |
| 2 Risk assessment | 5 | | |
| 3 Product security | 15 | | |
| 4 Vulnerability handling | 10 | | |
| 5 Reporting (**live**) | 10 | | |
| 6 Support period | 5 | | |
| 7 Documentation | 11 | | |
| 8 Conformity | 6 | | |
| 9 On the market | 5 | | |
| 10 Supply chain | 5 | | |
| **Total** | **87** | | |

Do section **5 first**: it has been legally required since 11 September 2026.

## Penalties (Art. 64), for prioritising

| Breach | Maximum fine (whichever is higher) |
|---|---|
| Annex I essential requirements, Art. 13 and 14 obligations | €15 million or 2.5 % of worldwide annual turnover |
| Other obligations | €10 million or 2 % |
| Incorrect, incomplete or misleading information to authorities | €5 million or 1 % |

## Sources

- Regulation (EU) 2024/2847 (Cyber Resilience Act), EUR-Lex: https://eur-lex.europa.eu/eli/reg/2024/2847/oj
- European Commission, CRA reporting obligations: https://digital-strategy.ec.europa.eu/en/policies/cra-reporting
- European Commission, CRA standardisation: https://digital-strategy.ec.europa.eu/en/policies/cra-standardisation
- ENISA, CRA Single Reporting Platform and FAQ: https://www.enisa.europa.eu/cra-srp/ · https://www.enisa.europa.eu/topics/product-security/single-reporting-platform-srp/frequently-asked-questions
- Status of EN 40000-1-x (Dec 2026): https://www.cyberresilienceact.eu/news/en-40000-1-3-vulnerability-standard-misses-30-november-2026-deadline.html
- Background in this repo: [CRA overview](README.md) · [What to implement](01-Implementation.md) · [Standards](../../19_Standards/README.md)
