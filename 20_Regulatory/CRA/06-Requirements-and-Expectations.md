# CRA requirements and expectations: every obligation, row by row

> [!WARNING]
> **Heads-up: how this content was made.** This table was built **with the help of Claude** (Anthropic's AI assistant) in **December 2026**, by reading the official text of **Regulation (EU) 2024/2847** on EUR-Lex (Articles 13, 14, 18–24, 28–32, 64 and Annexes I–VII). The **Requirement** column **paraphrases** the regulation; it is not the legal text. The **Expectation** column is our engineering interpretation: what an assessor, notified body or market surveillance authority is likely to want to see. It is not an official interpretation and not legal advice. Always check the [official text](https://eur-lex.europa.eu/eli/reg/2024/2847/oj) and the [Commission guidance](https://eur-lex.europa.eu/eli/C/2026/6013).

[← CRA](README.md) · [Per-product checklist](03-Checklist.md) · [Business-unit assessment](05-Business-Unit-Assessment.md) · [What to implement](01-Implementation.md)

**How to use it:** one row per obligation. Columns:

- **Ref**: where it is in the regulation.
- **Requirement**: what the law asks, paraphrased.
- **Expectation (evidence)**: what you should be able to show.
- **Checklist**: the matching item in the [per-product checklist](03-Checklist.md).

A spreadsheet version, with Owner / Status / Evidence columns, is [CRA-Requirements-Expectations.csv](CRA-Requirements-Expectations.csv).

| Group | Rows | Applies from |
|---|---|---|
| A. Annex I Part I: product security properties | R01–R14 | 11 Dec 2027 |
| B. Annex I Part II: vulnerability handling | R15–R22 | 11 Dec 2027 |
| C. Article 13: manufacturer obligations | R23–R47 | 11 Dec 2027 |
| D. Article 14: reporting | R48–R57 | **11 Sep 2026 (already live)** |
| E. Annex II: information for users | R58–R66 | 11 Dec 2027 |
| F. Annex VII and Article 31: technical documentation | R67–R76 | 11 Dec 2027 |
| G. Articles 28–30, Annex V: declaration of conformity and CE marking | R77–R84 | 11 Dec 2027 |
| H. Article 32: conformity assessment by class | R85–R88 | 11 Dec 2027 |
| I. Articles 18–24: other economic operators | R89–R96 | 11 Dec 2027 (reporting parts earlier) |
| J. Article 64: penalties | R97–R99 | – |

---

## A. Annex I Part I: product security properties

| ID | Ref | Requirement (paraphrased) | Expectation (evidence) | Checklist |
|---|---|---|---|---|
| R01 | Annex I Part I (1) | Design, develop and produce the product so its cybersecurity level fits its risks. | A documented risk assessment (TARA) that drives the security requirements; a secure development process (e.g. IEC 62443-4-1 / ISO/SAE 21434) with records for this product. | 2.1–2.3 |
| R02 | Annex I Part I (2)(a) | Place it on the market without known exploitable vulnerabilities. | Release gate: SBOM-based vulnerability scan with every finding triaged (fixed, not affected with a VEX justification, or not exploitable with reasoning); pen-test or fuzzing report; no open known-exploitable issue at release. | 3.1 |
| R03 | Annex I Part I (2)(b) | Ship with a secure-by-default configuration, and allow resetting to the original state. | No shared default passwords (unique per device or set at first use); debug interfaces locked in production; unused services off; a documented factory reset that restores the secure configuration; configuration review report. | 3.2 |
| R04 | Annex I Part I (2)(c) | Allow vulnerabilities to be fixed by security updates: automatic updates on by default with an easy opt-out, user notification of available updates, and an option to postpone them. | Signed update mechanism (with anti-rollback); default setting = automatic; user-facing opt-out and postpone; notification design; test report of the update path, including failure and recovery. | 3.3 |
| R05 | Annex I Part I (2)(d) | Protect against unauthorised access with suitable controls (authentication, identity or access management), and report possible unauthorised access. | An interface inventory showing authentication on each (network, local, debug, service tools); brute-force protection; access-control design; security events raised on failed or suspicious access. | 3.4 |
| R06 | Annex I Part I (2)(e) | Protect the confidentiality of stored, transmitted or processed data, e.g. by state-of-the-art encryption. | Crypto design: algorithms and key lengths, TLS/DTLS configuration, encryption at rest; key storage in an HSM, TEE or secure element; key management (generation, provisioning, rotation, destruction). | 3.5 |
| R07 | Annex I Part I (2)(f) | Protect the integrity of stored, transmitted or processed data, commands, programs and configuration against unauthorised changes, and report corruption. | Secure boot chain, signed firmware and configuration, message authentication (e.g. SecOC, TLS), integrity checks at run time; integrity failures logged and reported. | 3.6 |
| R08 | Annex I Part I (2)(g) | Process only data (personal or other) that is adequate, relevant and limited to the intended purpose (data minimisation). | A data inventory (what, why, where, how long); justification for each data item; telemetry minimised or optional. | 3.7 |
| R09 | Annex I Part I (2)(h) | Protect the availability of essential functions, also after an incident, including resilience against denial-of-service attacks. | Essential functions listed; DoS tests (flooding, malformed input); watchdogs and safe degraded modes; recovery tests. | 3.8 |
| R10 | Annex I Part I (2)(i) | Minimise the product's own negative impact on the availability of services provided by other devices or networks. | Rate limits and back-off in network code; tests showing the device cannot be abused to flood others; well-behaved retry logic. | 3.9 |
| R11 | Annex I Part I (2)(j) | Design to limit attack surfaces, including external interfaces. | Port and service scan results; justification for every open interface; debug ports, shells and test code removed or locked; minimal OS image. | 3.10 |
| R12 | Annex I Part I (2)(k) | Design to reduce the impact of an incident using appropriate exploitation-mitigation mechanisms and techniques. | Compiler hardening (stack protector, FORTIFY, PIE/ASLR, CFI where available); privilege separation; sandboxing; MPU/MMU or hypervisor isolation; evidence these are enabled in release builds. | 3.11 |
| R13 | Annex I Part I (2)(l) | Provide security-related information by recording and monitoring relevant internal activity (access to or modification of data, services or functions), with a user opt-out. | Security event log design (which events, where stored, protection of the log); monitoring or IDS hooks; user opt-out documented. | 3.12 |
| R14 | Annex I Part I (2)(m) | Let users securely and easily remove all data and settings permanently, and, where data can be transferred to other products or systems, do so securely. | A "secure erase / factory reset" function that also destroys keys (crypto-erase); verification test; secure export/transfer where offered. | 3.13 |

## B. Annex I Part II: vulnerability handling (for the whole support period)

| ID | Ref | Requirement (paraphrased) | Expectation (evidence) | Checklist |
|---|---|---|---|---|
| R15 | Annex I Part II (1) | Identify and document vulnerabilities and components, including an SBOM in a commonly used machine-readable format covering at least top-level dependencies. | SPDX or CycloneDX SBOM generated by the build for every release and hardware variant; archived with the release; component list linked to vulnerability monitoring. | 4.1 |
| R16 | Annex I Part II (2) | Address and remediate vulnerabilities without delay, including by security updates; where technically feasible, ship security updates separately from functionality updates. | Vulnerability-handling procedure with severity-based fix times; release history showing security-only updates; tracking from report to fix. | 4.2 |
| R17 | Annex I Part II (3) | Apply effective and regular tests and reviews of the product's security. | Security test plan; CI security tests (SAST, SCA, fuzzing); periodic pen tests; review records. | 4.3 |
| R18 | Annex I Part II (4) | Once an update is available, publicly disclose fixed vulnerabilities (description, affected products, impact, severity, remediation help), with delay allowed only in justified cases. | Published security advisories (CSAF) per fixed vulnerability; advisory page; any delay justified in writing. | 4.4 |
| R19 | Annex I Part II (5) | Put in place and enforce a coordinated vulnerability disclosure (CVD) policy. | Published CVD policy (aligned with ISO/IEC 29147 / 30111); records showing it is followed. | 4.5 |
| R20 | Annex I Part II (6) | Make it easy to share information on potential vulnerabilities, including by providing a contact address for reporting them. | Published PSIRT contact (e-mail/web form, `security.txt`), monitored, with acknowledgement times. | 4.6 |
| R21 | Annex I Part II (7) | Provide mechanisms to distribute updates securely, so fixes are applied in a timely manner, automatically where applicable. | Secure distribution channel (signed packages, authenticated servers, integrity checks); delivery metrics. | 4.7 |
| R22 | Annex I Part II (8) | Disseminate security updates without delay and, unless agreed otherwise for tailor-made products, free of charge, with advisory messages giving users the information and actions they need. | Update policy stating "free of charge"; user advisories per update; release notes describing security fixes and required actions. | 4.8 |

## C. Article 13: manufacturer obligations

| ID | Ref | Requirement (paraphrased) | Expectation (evidence) | Checklist |
|---|---|---|---|---|
| R23 | Art. 13(1) | When placing the product on the market, ensure it was designed, developed and produced according to Annex I Part I. | Traceability from each Annex I Part I item to design, implementation and test evidence (rows R01–R14). | 3.x |
| R24 | Art. 13(2) | Assess the product's cybersecurity risks and use the results in planning, design, development, production, delivery and maintenance, to minimise incidents and their impact, including on users' health and safety. | Risk assessment referenced in requirements, design reviews and test plans; risk treatment decisions recorded. | 2.1 |
| R25 | Art. 13(3) | Document the risk assessment and update it as needed during the support period; it must cover intended purpose, reasonably foreseeable use, conditions of use and operating environment, assets, expected lifetime, and how each Annex I requirement applies. | A versioned risk assessment with all these elements; a statement per Annex I item on how it is met or why it does not apply; review dates. | 2.1–2.2, 2.4 |
| R26 | Art. 13(4) | Include the risk assessment in the technical documentation; where an Annex I Part I requirement is not applicable, justify that there. | Technical file contains the risk assessment and written justifications for every "not applicable". | 2.5 |
| R27 | Art. 13(5) | Exercise due diligence when integrating third-party components, including free and open-source software, so they do not compromise the product's security. | Component selection criteria; supplier assessments; OSS health checks (maintenance, security policy, CVEs); records per component. | 10.1–10.3 |
| R28 | Art. 13(6) | Report vulnerabilities found in an integrated component (including open source) to whoever maintains it; remediate; share the fix or code with the maintainer where appropriate. | Upstream-reporting procedure and records (tickets, e-mails to maintainers, upstream patches). | 4.10, 10.5 |
| R29 | Art. 13(7) | Systematically document relevant cybersecurity aspects (including known vulnerabilities and relevant third-party information) and update the risk assessment where needed. | Vulnerability register per product; threat-intel inputs; risk assessment updates triggered by new information. | 2.4, 9.1 |
| R30 | Art. 13(8) | Handle vulnerabilities effectively, per Annex I Part II, during the support period. The support period reflects expected use time, is at least 5 years (shorter only if the product is expected to be used for less), and the manufacturer keeps vulnerability-handling policies and processes. | Support-period decision record (method, inputs, result); vulnerability-handling process covering the whole period; budget/plan for it. | 6.1 |
| R31 | Art. 13(9) | Keep each security update available for at least 10 years after it is issued, or for the rest of the support period if that is longer. | Update archive and hosting plan with a retention policy; test that old updates can still be downloaded. | 6.3 |
| R32 | Art. 13(10) | Where later substantially modified versions exist, vulnerability handling may be limited to the latest version, provided users of earlier versions can get it free of charge and without extra cost or effort. | Version policy explaining which versions are supported; free upgrade path documented. | 6.x |
| R33 | Art. 13(11) | Public archives of old software versions are allowed, but users must be clearly warned of the risks of using unsupported versions. | Warnings on archive/download pages for unsupported versions. | 6.4 |
| R34 | Art. 13(12) | Before placing on the market: draw up the technical documentation, carry out the conformity assessment, draw up the EU declaration of conformity and affix the CE marking. | Release checklist that blocks EU shipment until the technical file, conformity assessment, DoC and CE marking are done. | 7.x, 8.x |
| R35 | Art. 13(13) | Keep the technical documentation and the EU declaration of conformity available to market surveillance authorities for at least 10 years after placing on the market, or for the support period if longer. | Document retention policy and controlled archive. | 7.9 |
| R36 | Art. 13(14) | Keep series production in conformity; take account of changes in design, production process, and the standards or specifications applied. | Change management that re-checks conformity; production test records. | 8.x |
| R37 | Art. 13(15) | Mark the product with a type, batch or serial number or other identifier; if impossible, put it on the packaging or an accompanying document. | Labelling specification; software version identification. | 7.11 |
| R38 | Art. 13(16) | Show the manufacturer's name, registered trade name or trademark, postal address, e-mail or other digital contact and, if available, website, on the product, packaging or accompanying document, in an easily understood language. | Label and packaging artwork; documentation template. | 7.11 |
| R39 | Art. 13(17) | Designate a single point of contact where users can report vulnerabilities; make it easy to find and not limited to automated tools. | Published contact point in user information and on the website; a human route as well as automated forms. | 4.9 |
| R40 | Art. 13(18) | Provide the Annex II information and instructions, clear and in an understandable language; keep them available for at least 10 years or the support period if longer; if online, keep them accessible and user-friendly. | User documentation set matching Annex II (rows R58–R66); hosting and retention plan. | 7.10 |
| R41 | Art. 13(19) | State the end date of the support period (at least month and year) clearly at the time of purchase, and, where technically feasible, notify users when support has ended. | Product pages, shop listings and packaging showing the end date; an end-of-support notification feature or process. | 6.2, 6.4 |
| R42 | Art. 13(20) | Provide a copy of the EU declaration of conformity, or a simplified version giving the internet address of the full one. | DoC (or simplified DoC per Annex VI) shipped with the product or linked. | 8.4 |
| R43 | Art. 13(21) | If the product or its processes are, or may be, non-compliant, immediately take corrective measures, or withdraw or recall the product as appropriate. | Non-conformity procedure; decision records; recall capability. | 9.2 |
| R44 | Art. 13(22) | On a reasoned request, give a market surveillance authority all information and documentation needed to show conformity, in an easily understood language, and cooperate on measures to remove risks. | Named responder; ability to deliver the technical file and SBOM quickly; language support. | 9.3 |
| R45 | Art. 13(23) | A manufacturer that stops operating (and so cannot comply) must inform the market surveillance authorities and, by any means available and as far as possible, users, before the cessation takes effect. | Business-continuity and end-of-business notification plan. | 9.4 |
| R46 | Art. 13(24) | (Commission) may specify the SBOM format and elements by implementing act. | Watch for the implementing act; keep the SBOM tooling adaptable (SPDX/CycloneDX, BSI TR-03183-2 fields). | 4.1 |
| R47 | Art. 13(25) | ADCO may decide on an EU-wide dependency assessment; authorities may request SBOMs for it and share anonymised, aggregated data. | Be able to supply SBOMs for whole product categories on request. | 4.1, 9.3 |

## D. Article 14: reporting (applies since 11 Sep 2026)

| ID | Ref | Requirement (paraphrased) | Expectation (evidence) | Checklist |
|---|---|---|---|---|
| R48 | Art. 14(1) | Notify any actively exploited vulnerability in the product to the coordinator CSIRT and ENISA at the same time, through the single reporting platform. | SRP registration; procedure defining "actively exploited" and "aware"; on-call decision makers; decision log. | 5.1–5.3 |
| R49 | Art. 14(2)(a) | Early warning for an actively exploited vulnerability without undue delay, at the latest 24 h after becoming aware, naming the Member States where the product is available, if applicable. | Early-warning template pre-filled per product family (incl. EU countries of sale); timestamps proving the 24 h. | 5.4 |
| R50 | Art. 14(2)(b) | Vulnerability notification within 72 h of becoming aware: general information about the product, the nature of the exploit and the vulnerability, corrective or mitigating measures taken, measures users can take, and sensitivity of the information. | Notification template; product data available within hours (SBOM, versions, installed base). | 5.4, 5.7 |
| R51 | Art. 14(2)(c) | Final report no later than 14 days after a corrective or mitigating measure is available: description and severity, information on the malicious actor if known, details of the security update or other measures. | Final-report template; link to the published advisory and update. | 5.4 |
| R52 | Art. 14(3) | Notify any severe incident with an impact on the product's security to the coordinator CSIRT and ENISA at the same time, through the single reporting platform. | Incident classification procedure (what is "severe"); link to the company incident-response plan. | 5.3, 5.5 |
| R53 | Art. 14(4) | For a severe incident: early warning within 24 h (saying whether unlawful or malicious action is suspected, and the Member States affected); incident notification within 72 h (nature, initial assessment, measures, user measures, sensitivity); final report within 1 month of the notification (description, severity, impact, threat type or root cause, mitigations). | Incident templates for the three stages; clock tracking from awareness. | 5.5 |
| R54 | Art. 14(5) | An incident is severe if it harms, or can harm, the product's ability to protect the availability, authenticity, integrity or confidentiality of sensitive or important data or functions, or if it has led or can lead to malicious code being introduced or run in the product or users' systems. | Decision criteria copied into the procedure with worked examples (e.g. compromised build server or signing key = severe). | 5.3 |
| R55 | Art. 14(6) | The CSIRT may ask for intermediate reports on status updates. | Ability to produce status updates on request during handling. | 5.7 |
| R56 | Art. 14(7) | Notifications go to the CSIRT of the Member State of the main EU establishment; without one, a fallback order applies (authorised representative, importer, distributor, then where most users are). | Documented determination of the coordinator CSIRT for each legal entity. | 5.2 |
| R57 | Art. 14(8) | After becoming aware, inform impacted users (and, where appropriate, all users) of the vulnerability or incident and any mitigation measures, where appropriate in a structured, machine-readable, easily automatable format; the CSIRT may inform users if the manufacturer does not do so in time. | User-notification channels (advisory page, CSAF feed, e-mail, in-app); templates; records of notifications sent. | 5.6 |

Art. 14(9)–(10) empower the Commission to adopt delegated and implementing acts (conditions for delaying dissemination; notification format). Watch for them and adapt templates.

## E. Annex II: information and instructions for users

| ID | Ref | Requirement (paraphrased) | Expectation (evidence) | Checklist |
|---|---|---|---|---|
| R58 | Annex II (1) | Manufacturer name, registered trade name or trademark, postal address, e-mail or other digital contact, and website if available. | Present in the user documentation and on the label (see R38). | 7.10 |
| R59 | Annex II (2) | The single point of contact for vulnerability reports, and where the coordinated vulnerability disclosure policy can be found. | Contact and CVD policy URL in the documentation. | 7.10 |
| R60 | Annex II (3) | Name and type of the product and any additional information that uniquely identifies it. | Product identification section. | 7.10 |
| R61 | Annex II (4) | Intended purpose, including the security environment provided by the manufacturer, and the product's essential functionalities and security properties. | "Intended use and security environment" section, consistent with the risk assessment. | 7.10 |
| R62 | Annex II (5) | Known or foreseeable circumstances (intended use or reasonably foreseeable misuse) that may lead to significant cybersecurity risks. | "Security risks and limitations" section. | 7.10 |
| R63 | Annex II (6) | Where applicable, the internet address of the EU declaration of conformity. | DoC URL. | 7.10, 8.4 |
| R64 | Annex II (7) | The type of technical security support offered and the end date of the support period during which vulnerabilities will be handled and updates provided. | Support statement with the end date (consistent with R41). | 7.10 |
| R65 | Annex II (8)(a)–(f) | Detailed instructions or an internet address for them on: secure commissioning and use over the lifetime; how changes to the product can affect data security; how to install security-relevant updates; secure decommissioning, including secure removal of user data; how to turn off automatic security updates where that setting is on by default; and, for products meant to be integrated into other products, the information the integrator needs to comply. | Secure-setup guide, update guide, decommissioning/erase guide, auto-update opt-out guide, and an integration guide for component products. | 7.10 |
| R66 | Annex II (9) | If the manufacturer decides to make the SBOM available to users, where it can be accessed. | SBOM location stated, or a deliberate decision not to publish it (not required). | 7.10 |

## F. Annex VII and Article 31: technical documentation

| ID | Ref | Requirement (paraphrased) | Expectation (evidence) | Checklist |
|---|---|---|---|---|
| R67 | Annex VII (1)(a)–(d) | General description: intended purpose; software versions affecting conformity; for hardware, photos or illustrations of external features, marking and internal layout; the Annex II user information. | Technical-file section 1 with these four parts. | 7.1 |
| R68 | Annex VII (2)(a) | Design and development description, including drawings and schemes and a description of the system architecture showing how software components build on or feed into each other and integrate into overall processing. | Architecture documents, block diagrams, data-flow diagrams, interface descriptions. | 7.2 |
| R69 | Annex VII (2)(b) | Vulnerability-handling specifications and means: including the SBOM, the CVD policy, evidence of a contact address for reporting, and the technical solutions chosen for secure distribution of updates. | PSIRT process description, SBOM reference, CVD policy, contact evidence, update-distribution design. | 7.3 |
| R70 | Annex VII (2)(c) | Description of production and monitoring processes and their validation. | Production/provisioning process (key injection, secure manufacturing), monitoring and validation records. | 7.2 |
| R71 | Annex VII (3) | The cybersecurity risk assessment, and how the Annex I Part I requirements apply. | Risk assessment with the Annex I applicability table (R25–R26). | 7.4 |
| R72 | Annex VII (4) | Relevant information taken into account to determine the support period. | Support-period decision record (R30). | 7.5 |
| R73 | Annex VII (5) | List of harmonised standards, common specifications or certification schemes applied (fully or partly, with the parts); where none, descriptions of the solutions adopted to meet Annex I. | Standards-applied list; for each Annex I item without a cited standard, the solution and the evidence (important while EN 40000 standards are not yet cited). | 7.6 |
| R74 | Annex VII (6) | Reports of tests carried out to verify conformity with Annex I Part I and Part II. | Test reports, pen-test reports, process audit evidence, mapped to Annex I items. | 7.7 |
| R75 | Annex VII (7) | A copy of the EU declaration of conformity. | Signed DoC in the file. | 7.8 |
| R76 | Annex VII (8) + Art. 31(1)–(4) | The SBOM, where applicable, further to a reasoned request from a market surveillance authority. The file is drawn up before placing on the market, kept up to date at least during the support period, may serve other EU laws too, and is in a language the notified body accepts. | SBOM producible on request; version-controlled technical file updated with each release; language plan. | 7.3, 7.9 |

## G. Articles 28–30 and Annex V: EU declaration of conformity and CE marking

| ID | Ref | Requirement (paraphrased) | Expectation (evidence) | Checklist |
|---|---|---|---|---|
| R77 | Art. 28(1), (4) | The manufacturer draws up the EU declaration of conformity, stating the Annex I requirements are met, and thereby takes responsibility for compliance. | Signed DoC per product (or product type). | 8.4 |
| R78 | Art. 28(2) + Annex V, VI | The DoC follows the Annex V model (or the simplified Annex VI form), contains the listed elements, is kept updated, and is translated as Member States require. | DoC template matching Annex V; translations. | 8.4 |
| R79 | Art. 28(3) | Where several EU laws require a declaration, a single declaration covers all of them. | One combined DoC (e.g. CRA + RED + EMC + LVD). | 8.4 |
| R80 | Annex V (1)–(4) | DoC content: product name, type and identification; name and address of the manufacturer or authorised representative; statement of sole responsibility; object of the declaration (identification allowing traceability, may include a photo). | DoC fields filled. | 8.4 |
| R81 | Annex V (5)–(8) | DoC content: statement of conformity with the relevant EU legislation; references to harmonised standards, common specifications or certifications used; notified body name, number, procedure and certificate where applicable; additional information and signature (place, date, name, function). | DoC fields filled; certificate references correct. | 8.4 |
| R82 | Art. 29, 30(1) | CE marking follows the general principles of Regulation (EC) 765/2008; it is visible, legible and indelible on the product, or on packaging and the DoC if that is not possible; for software, on the DoC or the website accompanying the software. | Marking artwork and placement; for software, CE shown on the download/product page or DoC. | 8.5, 8.6 |
| R83 | Art. 30(2)–(3) | The marking may be smaller than 5 mm if still visible and legible; it is affixed before placing on the market. | Label review record. | 8.5 |
| R84 | Art. 30(4) | Where a notified body is involved in the production phase (module H), its identification number follows the CE marking. | Correct marking for module H products. | 8.5 |

## H. Article 32: conformity assessment routes by class

| ID | Ref | Class | Allowed routes (paraphrased) | Expectation (evidence) |
|---|---|---|---|---|
| R85 | Art. 32(1) | Default products | Internal control (Module A, Annex VIII Part I); or EU-type examination + internal production control (Module B+C); or full quality assurance (Module H); or an EU cybersecurity certification scheme where available. | Classification record; chosen route; Module A self-assessment file. |
| R86 | Art. 32(2) | Important Class I (Annex III, Class I: e.g. identity and access management, browsers, password managers, anti-malware, VPN, network management, SIEM, boot managers, PKI, network interfaces, operating systems, routers/modems/switches, microprocessors and microcontrollers with security functions, ASICs/FPGAs with security functions, smart-home assistants and security products, connected toys, certain wearables) | Module A **only** if harmonised standards, common specifications or a certification scheme (at least "substantial") are applied in full; otherwise Module B+C or Module H with a notified body. | Evidence of full application of a cited standard, **or** notified-body certificate. Until standards are cited, plan for a notified body. |
| R87 | Art. 32(3) | Important Class II (Annex III, Class II: hypervisors and container runtimes, firewalls and IDS/IPS, tamper-resistant microprocessors and microcontrollers) | Module B+C, Module H, or an EU cybersecurity certification scheme at least at "substantial" level. | Notified-body certificate or EU certificate. |
| R88 | Art. 32(4)–(6) | Critical (Annex IV: hardware devices with security boxes, smart-meter gateways and other advanced security devices incl. secure cryptoprocessing, smartcards and similar incl. secure elements) | A European cybersecurity certificate where required by a Commission act under Art. 8(1); otherwise the Class II routes. FOSS in Annex III categories may use Module A if its technical documentation is public. Notified-body fees are reduced for micro and SMEs. | EUCC (or other scheme) certificate, or Class II route evidence. |

## I. Articles 18–24: other economic operators

| ID | Ref | Requirement (paraphrased) | Expectation (evidence) | Checklist |
|---|---|---|---|---|
| R89 | Art. 18 | A manufacturer may appoint an authorised representative by written mandate (not for design/risk/vulnerability duties or the technical documentation itself). The representative keeps the DoC and technical documentation available for 10 years or the support period, answers authority requests and cooperates. | Written mandate listing tasks; representative has access to the file. | 1.5 |
| R90 | Art. 19(1)–(3) | Importers place only compliant products on the market, and only if the manufacturer's processes meet Annex I Part II; before doing so they check the conformity assessment, technical documentation, CE marking, DoC, user information and manufacturer identification. Non-conforming products must not be placed; significant risks are reported. | Importer verification checklist per product. | 9.5 |
| R91 | Art. 19(4)–(8) | Importers add their own contact details on the product or packaging, take corrective action or withdraw/recall, report vulnerabilities to the manufacturer, keep the DoC for 10 years or the support period, cooperate with authorities, and inform authorities and users if the manufacturer stops operating. | Importer label; records. | 9.5 |
| R92 | Art. 20 | Distributors act with due care: verify the CE marking and that the manufacturer and importer met their duties; don't make non-conforming products available; ensure corrective action; report vulnerabilities; cooperate; inform if the manufacturer stops operating. | Distributor verification records. | 9.5 |
| R93 | Art. 21 | An importer or distributor that sells under its own name or trademark, or makes a substantial modification, becomes the manufacturer (Articles 13 and 14 apply). | Check rebranding/OEM deals and modifications. | 0.7, 0.8 |
| R94 | Art. 22 | Anyone else who substantially modifies a product and makes it available is a manufacturer for the affected part, or for the whole product if the modification affects its overall cybersecurity. | Substantial-modification assessment for own and third-party modifications. | 0.8 |
| R95 | Art. 23 | Economic operators identify to authorities, on request, who supplied them and whom they supplied, for 10 years after receiving and after supplying the product. | Supply-chain traceability records kept 10 years. | 9.x |
| R96 | Art. 24 | Open-source software stewards document a verifiable cybersecurity policy (vulnerability handling, voluntary reporting), cooperate with authorities, and have reporting duties under Art. 14 for vulnerabilities and incidents linked to their development infrastructure. | Steward policy; reporting route (if you act as a steward for a project). | 10.3 |

## J. Article 64: penalties (maximum fines)

| ID | Ref | Breach | Maximum fine (whichever is higher) |
|---|---|---|---|
| R97 | Art. 64(2) | Annex I essential requirements; manufacturer obligations (Art. 13, 14) | €15 million or 2.5 % of worldwide annual turnover |
| R98 | Art. 64(3) | Other listed obligations, e.g. Art. 18–23, 28, 30(1)–(4), 31(1)–(4), 32(1)–(3), 53 | €10 million or 2 % of worldwide annual turnover |
| R99 | Art. 64(4) | Incorrect, incomplete or misleading information to notified bodies or market surveillance authorities | €5 million or 1 % of worldwide annual turnover |

## Sources

- Regulation (EU) 2024/2847, official text on EUR-Lex (articles and annexes read in Dec 2026): https://eur-lex.europa.eu/eli/reg/2024/2847/oj · HTML: https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ:L_202402847
- Commission guidance on applying the CRA (27 Jul 2026, OJ C/2026/6013): https://eur-lex.europa.eu/eli/C/2026/6013
- ENISA Single Reporting Platform: https://www.enisa.europa.eu/cra-srp/
