# EU Cyber Resilience Act (CRA): Regulation (EU) 2024/2847

[← Regulatory](../README.md) · [What you need to implement](01-Implementation.md) · [FAQ from the Commission, ENISA, vendors and automotive](02-FAQ.md)

> [!WARNING]
> **Heads-up: how this content was made.** Summarised from the **official regulation text** (EUR-Lex), the **Commission's guidance** (adopted 27 July 2026, published in the Official Journal as C/2026/6013 on 17 Nov 2026), **ENISA** Single Reporting Platform pages, CEN-CENELEC standard announcements, and vendor/industry pages, **with the help of Claude** (Anthropic's AI assistant). Status checked on **14 Dec 2026**. This is not legal advice: the regulation text is the only binding source, and only the Court of Justice can interpret it authoritatively.

## In one paragraph

The CRA is an EU **product law** for cybersecurity: every **product with digital elements** (hardware or software that can connect to a device or network) placed on the EU market must meet **essential cybersecurity requirements** (Annex I) for its whole life, carry a **CE mark** for cybersecurity, and its manufacturer must handle vulnerabilities, ship security updates for a declared **support period** (normally at least 5 years), and **report actively exploited vulnerabilities and severe incidents** to ENISA's platform within **24 hours**.

## Timeline

```mermaid
timeline
    title CRA milestones
    10 Dec 2024 : Regulation enters into force
    Dec 2025 : First Commission FAQ
    3 Mar 2026 : Draft Commission guidance for consultation
    11 Jun 2026 : Rules on notifying conformity assessment bodies apply
    27 Jul 2026 : Commission guidance adopted (OJ C/2026/6013, 17 Nov 2026)
    11 Sep 2026 : Reporting obligations (Art. 14) apply, ENISA Single Reporting Platform live
    Nov 2026 : EN 40000-1-1 and EN 40000-1-2 published, EN 40000-1-3 (vulnerability handling) still pending
    11 Dec 2027 : All obligations apply, CE marking under the CRA
```

**Now (Dec 2026):** reporting is **already mandatory**. ENISA reports that its platform became operational on 11 September 2026, the day Article 14 started to apply, and was upgraded to version 1.2.1 on 20 October 2026. The full product requirements apply from **11 December 2027**.

## Is my product in scope?

```mermaid
flowchart TB
    A{"Hardware or software product<br/>with a data connection to a device or network?"} -- "no" --> OUT1["Not in CRA scope"]
    A -- "yes" --> B{"Covered by excluded sector law?<br/>medical devices (2017/745, 2017/746),<br/>motor vehicles (2019/2144), aviation, marine,<br/>national security / defence"}
    B -- "yes" --> OUT2["Excluded: that sector law applies<br/>(cars: UN R155/R156)"]
    B -- "no" --> C{"Identical spare part made to the same spec?"}
    C -- "yes" --> OUT3["Excluded (Art. 2(6))"]
    C -- "no" --> D{"Pure SaaS / remote service<br/>not needed for a product's function?"}
    D -- "yes" --> OUT4["Not a product (maybe NIS2)"]
    D -- "no" --> E{"Free open-source software<br/>not monetised?"}
    E -- "yes" --> OUT5["Out of scope (stewards have light duties)"]
    E -- "no" --> F["IN SCOPE: classify it"]
    F --> G{"Listed in Annex III / IV?"}
    G -- "no" --> DEF["Default (~90 % of products):<br/>self-assessment (module A)"]
    G -- "Annex III class I" --> C1["Important class I<br/>module A only if harmonised standards fully applied,<br/>else third party (B+C or H)"]
    G -- "Annex III class II" --> C2["Important class II<br/>third party (B+C, H) or EUCC"]
    G -- "Annex IV" --> C3["Critical<br/>EUCC certification where required"]
```

## The four product classes compared

Classification decides **how you prove conformity** (self-assessment or a third party). It does **not** change the
security requirements themselves: Annex I applies to every class. A product is classed by its **core functionality**;
building an important component (e.g. a secure MCU) into your product does not by itself make your product important.

| Aspect | **Default** | **Important Class I** | **Important Class II** | **Critical** |
|---|---|---|---|---|
| Where defined | Not listed in an annex | Annex III, Class I | Annex III, Class II | Annex IV |
| Rough share of products | Large majority (the Commission's impact assessment estimated about 90 %) | Small | Very small | Very small |
| Why it is listed | Ordinary risk | Core function is security-relevant (protects, controls access, runs other software, connects networks) | Same, but with higher risk or used in critical environments | Critical dependency for essential entities; failure could disrupt supply chains |
| Security requirements | Annex I Part I and II | Same | Same | Same |
| Conformity route (Art. 32) | Free choice: **Module A** (self-assessment), B+C, H, or an EU certification scheme | **Module A only if** harmonised standards, common specifications or an EU certification scheme (at least "substantial") are **fully** applied; otherwise **B+C or H** with a notified body | **B+C or H** with a notified body, or an EU certification scheme at least "substantial" | **European cybersecurity certificate** (e.g. EUCC) where a Commission delegated act requires it (Art. 8(1)); otherwise the Class II routes |
| Notified body needed? | No | Only if no cited standard / scheme is applied in full (today: **yes in practice**, as no CRA standard is cited yet) | Yes (or certification body) | Yes (certification body) |
| Role of harmonised standards | Optional; give presumption of conformity once cited | Decide whether self-assessment is allowed | Help the notified body, do not remove it | Certification scheme dominates |
| CE marking | Yes | Yes | Yes (with notified-body number if Module H) | Yes |
| Other obligations (support period, SBOM, reporting, documentation) | All apply | All apply | All apply | All apply |
| Open-source exception | – | FOSS may use Module A if its technical documentation is public (Art. 32(5)) | Same | – |
| Typical cost / time to show conformity | Internal effort only | Internal effort + notified-body fees and queue (months) if no standard applied | Notified-body fees and queue | Certification effort (often months), as for Common Criteria / EUCC |

### Full list of categories (Annex III and IV, paraphrased)

| Class | # | Category | Example in embedded / automotive work |
|---|---|---|---|
| Important I | 1 | Identity management and privileged-access management software and hardware, incl. authentication and access-control readers (incl. biometric) | Access-control readers, key-management tools |
| Important I | 2 | Standalone and embedded browsers | Infotainment browser engine sold as a product |
| Important I | 3 | Password managers | – |
| Important I | 4 | Software that searches for, removes or quarantines malware | – |
| Important I | 5 | Products with a VPN function | Telematics gateways with VPN |
| Important I | 6 | Network management systems | Fleet / network management tools |
| Important I | 7 | Security information and event management (SIEM) systems | Vehicle SOC / SIEM software |
| Important I | 8 | Boot managers | Standalone bootloaders sold as products |
| Important I | 9 | Public key infrastructure and digital certificate issuance software | PKI for device certificates |
| Important I | 10 | Physical and virtual network interfaces | Ethernet / CAN-to-IP interface modules |
| Important I | 11 | Operating systems | Embedded Linux distributions, RTOS sold as products |
| Important I | 12 | Routers, internet-connected modems, switches | Cellular routers, Ethernet switches |
| Important I | 13 | Microprocessors with security-related functionalities | SoCs with secure boot, TrustZone, crypto |
| Important I | 14 | Microcontrollers with security-related functionalities | MCUs with HSM, secure boot (sold separately) |
| Important I | 15 | ASICs and FPGAs with security-related functionalities | – |
| Important I | 16 | General-purpose smart-home virtual assistants | – |
| Important I | 17 | Smart-home security products (smart locks, security cameras, baby monitors, alarms) | – |
| Important I | 18 | Internet-connected toys with social interaction or location tracking | – |
| Important I | 19 | Personal wearables for health monitoring (not medical devices), or wearables for children | – |
| Important II | 1 | Hypervisors and container runtime systems supporting virtualised execution | Automotive hypervisors (e.g. QNX Hypervisor, Gunyah) sold as products |
| Important II | 2 | Firewalls and intrusion detection or prevention systems | IDS/IPS products, firewall gateways |
| Important II | 3 | Tamper-resistant microprocessors | Secure processors evaluated against physical attacks |
| Important II | 4 | Tamper-resistant microcontrollers | Secure MCUs with tamper resistance |
| Critical | 1 | Hardware devices with security boxes | HSM appliances |
| Critical | 2 | Smart-meter gateways and other devices for advanced security, incl. secure cryptoprocessing | Smart-meter gateways |
| Critical | 3 | Smartcards or similar devices, incl. secure elements | Secure elements (e.g. eSE, SIM-class chips) |

The Commission's implementing act under Art. 7(4) gives the **technical description** of each category: check it on
EUR-Lex before you decide, because the short names above can mislead. For example, "microcontrollers with
security-related functionalities" has a narrower meaning than "every MCU with a crypto block". Per-row obligations and
the evidence expected for each route: [Requirements and expectations, rows R85–R88](06-Requirements-and-Expectations.md#h-article-32-conformity-assessment-routes-by-class).

## Who has which role

| Role | Main duties |
|---|---|
| **Manufacturer** (incl. anyone who puts their name on it) | Meet Annex I, risk assessment, technical documentation, conformity assessment, CE mark, support period, vulnerability handling, **reporting** |
| **Importer** | Only place compliant products on the market; check CE mark and documentation |
| **Distributor** | Check CE mark and documents; act on non-compliance |
| **Open-source software steward** | Cybersecurity policy, cooperation with authorities, limited reporting |
| **Anyone substantially modifying** a product | Becomes the manufacturer for the modified product |

## Penalties

Up to **€15 million or 2.5 %** of worldwide annual turnover for breaching the essential requirements or the obligations in Articles 13–14; up to €10 million / 2 % for other obligations; up to €5 million / 1 % for supplying incorrect or misleading information.

## Pages

| Page | Content |
|---|---|
| [What you need to implement](01-Implementation.md) | Every requirement turned into tasks: Annex I Part I (product) and Part II (vulnerability handling), reporting, documentation, conformity assessment, standards, a 12-month plan, and how it maps to an embedded/automotive product |
| [FAQ](02-FAQ.md) | Questions answered by the Commission, ENISA, chip vendors (NXP, ST, Infineon, Microchip, Nordic) and the automotive industry |
| [Checklist](03-Checklist.md) | 87-item compliance checklist from scope to CE marking, with article references, a self-score table and a CSV tracker ([CRA-Checklist.csv](CRA-Checklist.csv)) |
| [8 key challenges and industry views](04-Key-Challenges-Industry-View.md) | What teams underestimate (reporting already live, "actively exploited", notified bodies, late standards, support period, SBOM, OTA substantial modification, components), with paraphrased views from vendors, foundations, labs, authorities and law firms |
| [Business-unit assessment](05-Business-Unit-Assessment.md) | Step-by-step CRA assessment for a whole business unit: 10 phases, 87 questions by role, requirements to check, RACI, gap scoring, roadmap, red flags; templates [BU-Product-Inventory-Template.csv](BU-Product-Inventory-Template.csv) and [BU-Assessment-Questions.csv](BU-Assessment-Questions.csv) |
| [Requirements and expectations](06-Requirements-and-Expectations.md) | 99 rows taken from the regulation text (Art. 13, 14, 18–24, 28–32, 64; Annex I, II, III/IV, V, VII), each with the expected evidence; CSV: [CRA-Requirements-Expectations.csv](CRA-Requirements-Expectations.csv) |

## References

- Regulation (EU) 2024/2847 (consolidated text): https://eur-lex.europa.eu/eli/reg/2024/2847/oj
- Commission guidance C/2026/6013 (OJ, 17 Nov 2026): https://eur-lex.europa.eu/eli/C/2026/6013
- Commission CRA pages: https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act · reporting: https://digital-strategy.ec.europa.eu/en/policies/cra-reporting
- ENISA Single Reporting Platform: https://www.enisa.europa.eu/cra-srp/ · SRP FAQ: https://www.enisa.europa.eu/topics/product-security/single-reporting-platform-srp/frequently-asked-questions
