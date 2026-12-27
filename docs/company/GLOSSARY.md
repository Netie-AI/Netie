# Glossary

Owner: solution lead
Status: draft

This page gives one plain meaning for each term used in the handbook, the product repos and the research snapshots. Each row names where the meaning comes from, so a reader can check it. If a row disagrees with `NETIE.md` or a repo file, that file wins. Nothing here is legal, tax or accounting advice; a lawyer, tax agent or accountant confirms the compliance terms before they go into a contract.

## How to read the source column

- A, C and E are the research snapshots listed under Sources. They are dated archives, not current truth.
- "E (file)" means snapshot E reports the meaning from that repo file.
- Any other entry is a file opened for this page.
- An acronym is spelled out only where a source spells it out.

## Terms

| Term | Meaning | Where it comes from |
|---|---|---|
| Abstain | The system says "I do not know" instead of guessing. | `NETIE.md` s3 |
| Action | The only write path; agents and people pass the same gate. | `NETIE.md` s3 |
| Adoption lane | Forking permissive open-source apps as rebranded surfaces; proposed, not accepted. | `NETIE.md` s6 |
| AR | Account role: leads the early deal and collects the cash. | A |
| BP | The annual plan: one page for twelve months, reviewed each quarter. | A |
| Change request | Written request for any change to scope, prompt, model or data; needs customer approval. | A |
| Competent person | In Malaysia, a person certified by Suruhanjaya Tenaga; required for electrical work. | C |
| Contract (`cortex-contract`) | The pinned wire models between DMS and Cortex, installed as a wheel. | `dms/docs/DEPLOY.md` |
| Control | The board view of Crew, not a separate product. | `NETIE.md` s3 |
| Crew | Cortex-Crew, the app that gives a company a team of AI helpers, one job each. In preview, no customer yet. | `NETIE.md` s3 |
| Founder's own tools | Owner Console, home page, butler, Tracker, Planner. Personal, never sold as they stand. | DR-0006 (proposed) |
| Custody | Where keys live and who may use them; plane 2. | `NETIE.md` s2 |
| Cyber Essentials | Singapore CSA mark: a desktop assessment of your self-assessment, covering AI and cloud. | C |
| Data intermediary | Singapore term for a party handling a client's personal data; needs a written contract. | C |
| DCP | Decision checkpoint in IPD: concept, plan, availability, end of life. | A |
| DPA | The contract template covering personal data we handle for a customer. | A, C |
| DPO | Data protection officer; Malaysia requires one above set data-subject thresholds. | C |
| DPTM | Singapore's Data Protection Trustmark, now SS 714; data intermediaries can apply. | C |
| DR | Decision record, tier 5, numbered `DR-####`; opened as proposed, accepted on merge. | `Internal/Rules/DOCUMENT_SYSTEM.md` |
| DSTE | Strategy cycle in four stages: design, deployment, execution and monitoring, evaluation. | A |
| Envelope | The answer object a customer receives: badge, values, sources and audit id. | `dms/CLAUDE.md` rule 10a |
| Eval set | Fixed test questions, including should-refuse cases, that phase acceptance is tied to. | A |
| FDE | Forward-deployed engineer: the person who runs a customer install. | `dms/docs/DEPLOY.md` |
| FR | Fulfilment role: leads delivery after the contract handover. | A |
| FreeRoute | OpenVault's routing decision on which model serves a call within budget. | `NETIE.md` s3 |
| Ghost run | A dry run in Constructor that writes nothing. | `constructor/docs/FDE_RUNBOOK.md` |
| GR 33 | Indonesia's regulation implementing its personal data law; it sets processor duties. | C |
| Hat | A role one person wears on a deal; hats are not headcount. | A |
| HITL | Human in the loop: a person must act before the work moves on. | E (`netie-control/STATUS.md`) |
| HUMAN_STOP | A step only a human may clear. | `OpenVault/STATUS.md` |
| Hypercare | A fixed window after go-live, agreed in the SOW: daily triage, then handover. | A |
| Hyperlift | The planned host for the live Constructor; its address answers 404 until it exists. | `constructor/docs/FDE_RUNBOOK.md` |
| IMDA Agentic framework | Singapore framework for agentic AI; one dimension is human approval checkpoints. | C |
| IPD | Product development model with six stages and four decision checkpoints. | A |
| IR | The compiled graph that Constructor posts to Cortex. | E (`constructor/README.md`) |
| Iron triangle | AR, SR and FR working one deal together; at Netie these are hats. | A |
| ISO/IEC 27001 | A recognised security standard under RMiT; planned at Netie, no certificate held. | C |
| ISO/IEC 42001 | The AI management system standard; planned after 27001, no certificate held. | C |
| ITR | Support flow: intake, handling, closure with a customer callback, then root-cause verification. | A |
| Lane | A parallel worker or answer route, such as a document lane. | E (`Cortex/CLAUDE.md`) |
| Least agency | Giving an agent only the tools, data scope and autonomy its task needs. | C (checklist item 2) |
| Leave-machine gate | OpenVault's check on whether data may leave the machine. | `NETIE.md` s3 |
| Ledger | A hash-chained, append-only record that makes a silent edit detectable. | `NETIE.md` s3 |
| LEW | A Singapore EMA-licensed electrical worker; only they may do electrical work. | C |
| LTC | Lead-to-cash sales flow: manage leads, then opportunities, then contract execution. | A |
| Manifest | A session's declaration of what it may touch; reads outside it are refused. | `NETIE.md` s3 |
| MAS AI guidelines | Singapore guidelines: banks stay accountable for third-party AI. | C |
| MPERS | One of two reporting frameworks a Malaysian private entity may use; the other is full MFRS. | C |
| MSA | The base contract template that sits with the SOW and NDA templates. | A |
| MTL | The flow that feeds LTC; at Netie, content and outreach. | A |
| MyInvois | Malaysia's e-invoice system; large buyers require e-invoices. | C |
| NCII | The eleven sectors under Malaysia's Cyber Security Act, including government and banking. | C |
| Netie Space | The Windows desktop preview app; it shares only a word with DMS Spaces. | `TAS/README.md` |
| NIST AI RMF | A risk framework with four functions: govern, map, measure, manage. | A |
| Ontology | The object types, links and actions that describe a company's data. | E (`constructor/README.md`) |
| `ov_` key | A key that OpenVault issues to a caller. | `constructor/docs/FDE_RUNBOOK.md` |
| OWASP LLM Top 10 | A list of ten risk classes for LLM applications, led by prompt injection. | C |
| P1 to P4 | Ticket severity grades; P1 and P2 need a root-cause note. | A |
| Pack | A vertical that registers into the engine; `PACK=dms` adds the DMS routes. | E (`TAS/TAS-CORTEX.md`) |
| PDPA | Personal data protection law; Malaysia and Singapore each have one. | C |
| Plane | One of five layers (silicon, inference, custody, governance, apps); Netie owns 2, 3 and 4. | `NETIE.md` s2 |
| PRD | Product requirements document, tier 3; it opens with a press release. | `Internal/Rules/DOCUMENT_SYSTEM.md` |
| Processor | A party handling personal data for a controller; Malaysian law now binds it directly. | C |
| Prompt injection | Hostile text in a prompt, page or document that tries to command the model. | C; `Pointer/docs/SAFETY.md` |
| RACI | A table of who does (R), owns (A), is consulted (C) and is informed (I). | A |
| RCA | The root-cause note written for each P1 or P2 incident. | A |
| RLS | Row level security, forced on the DMS tenant tables in Postgres. | `dms/docs/DEPLOY.md` |
| RMiT | Bank Negara Malaysia policy whose paragraphs set vendor contract terms, such as incident notice. | C |
| Safe path | The one request shape: app -> Cortex -> OpenVault -> run -> Cortex -> app. | `NETIE.md` s4 |
| SLA | One per service: measurable targets, stated exclusions, reviewed on every service change. | A |
| SOC 2 | An audit report asked for mainly by US and multinational buyers. | C |
| SOW | The document that fixes scope and acceptance for the work sold. | A |
| SP | The strategy plan; Netie keeps one page covering three years. | A |
| Space (DMS) | An access-scoped sandbox over selected data sources. | `NETIE.md` s3 |
| SR | Solution role: leads the bid. | A |
| SST | Malaysian service tax; covers consultancy and IT services above a registration threshold. | C |
| Steward | The DMS identity that approves definitions, chosen once per customer at install. | `dms/docs/DEPLOY.md` |
| TAS | Technical Architecture Specification: one living file per product. | `TAS/README.md` |
| TR | Technical review held inside IPD's concept, plan and develop stages. | A |
| UAT | The customer sign-off that, with passed evals, ends the Build phase. | A |
| Unseal | The operator step that unlocks the vault by hand after every restart. | `dms/docs/DEPLOY.md` |
| WP | White paper, tier 2: why the world needs this and why existing tech falls short. | `Internal/Rules/DOCUMENT_SYSTEM.md` |
| WRONG | The count of wrong answers in a prove run; the install check fails above 0. | `dms/docs/DEPLOY.md` |

## What is measured and what is assumed

- Measured: every meaning was taken from the named file or snapshot and reworded. The page holds 82 terms.
- Measured: no standard listed here is held by Netie. Each is planned.
- Assumed: the Netie readings of the management terms (MTL as content and outreach, iron triangle as hats, one-page SP and BP) are snapshot A's judgement calls.
- Assumed: "least agency" is our label for checklist item 2 in snapshot C, which names the risk "Excessive Agency" instead.
- Not in any source: the full names behind IPD, ITR, MTL, DSTE, RMiT, NCII, MPERS, SST, MSA, SOW, SLA, UAT and RACI. They stay unexpanded until a source is filed.
- Not confirmed: the thresholds behind DPO, SST and the Singapore marks change. Check snapshot C, then check again before use.

## Sources

- `docs/bin/research-2026-12/A-company-structure.md` (snapshot A)
- `docs/bin/research-2026-12/C-compliance-legal-finance.md` (snapshot C)
- `docs/bin/research-2026-12/E-platform-catalogue.md` (snapshot E)
- `NETIE.md`; `TAS/README.md`; `Internal/Rules/DOCUMENT_SYSTEM.md`
- `dms/docs/DEPLOY.md`; `dms/CLAUDE.md`; `constructor/docs/FDE_RUNBOOK.md`; `OpenVault/STATUS.md`; `Pointer/docs/SAFETY.md`
