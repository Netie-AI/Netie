# Safety and security

Owner: security owner
Status: draft

This page sets the safety rules for Netie delivery work: what must be shown before an AI assistant goes live, how an AI server is installed on site, and what happens when something goes wrong. It predates the first customer, so each rule is a commitment, not a record. It is not legal advice; a lawyer checks contract clauses.

## 1. The safety position

1. Reads are manifest-enforced: a query that cannot be proven to stay inside its declared scope is refused.
2. Actions are the only write path. People and agents use the same gate.
3. Writes land in a hash-chained ledger, so a silent edit is detectable.
4. The system abstains instead of guessing.
5. These four controls (`NETIE.md` section 3) are design. The repos say they are partly built, so we show evidence or state the gap.

## 2. Pre-go-live checklist

Nothing goes live until every row is signed (checks and frameworks: snapshot C). The builder of a thing does not sign for it. Netie holds no certification yet.

| # | Check | How we show it | Source framework | Who signs |
|---|---|---|---|---|
| 1 | Use-case risk record | One signed page | NIST AI RMF; ISO/IEC 23894 | Customer's use-case owner |
| 2 | Tools, data scope, autonomy limited | Manifest and tool list | OWASP LLM03; IMDA Agentic | Security owner |
| 3 | Human approval for every write | Approval shown in the log | IMDA Agentic | Delivery lead |
| 4 | Prompt injection tests, including via documents | Test report | OWASP LLM01; MITRE ATLAS | Security owner |
| 5 | Outputs validated before use | The check and its test evidence | OWASP LLM10 | Solution lead |
| 6 | Leakage tests, PII masking, no-training clause | Test report; contract clause | OWASP LLM02; PDPA | Security owner |
| 7 | Per-agent identity and role-based access | Access register | OWASP Agentic; RMiT 10.52 | Security owner |
| 8 | Per-user vector store access | Cross-user retrieval test | OWASP LLM09 | Security owner |
| 9 | Pinned models and libraries, SBOM | Lock files, image digests, SBOM | OWASP LLM04 | Delivery lead |
| 10 | Rate and cost limits | A call over the cap is refused | OWASP LLM06 | Delivery lead |
| 11 | Accuracy evaluation with a pass mark | Eval result with the number of trials | OWASP LLM07; NIST AI 600-1 | Solution lead |
| 12 | Immutable logs of prompts, tool calls, approvals | Ledger verification output | MAS AI risk guidelines | Security owner |
| 13 | Tested rollback and kill switch | Drill run | RMiT 10.48(d),(f) | Delivery lead |
| 14 | Model change control | Change request, re-test, customer notice | RMiT 10.12 | Founder |
| 15 | Incident runbook | Section 4 with contacts | PDP guideline (MY); PDPC (SG); GR 33 (ID) | Security owner |
| 16 | Data location and transfer basis | Written record | MY cross-border guidelines; GR 33 | Security owner |
| 17 | Electrical work by the required person | Licence on file (section 3) | ST competent person; EMA licence | Delivery lead |
| 18 | Power and thermal check against the customer's data-centre spec (section 3) | Check sheet | ASHRAE, TIA-942: not confirmed | Customer's facility owner |
| 19 | Staff training | Training record | RMiT 10.48(i) | Security owner |

## 3. On-site AI server installation

The server vendor's manual and the customer's site rules win over this page.

1. Only the person the country requires does electrical work (snapshot C). Malaysia: a competent person certified by Suruhanjaya Tenaga. Singapore: an EMA-licensed electrical worker whose licence class covers the load. Indonesia: not confirmed; ask the customer's facility owner. Our engineers plug into commissioned outlets only.
2. Power and thermal: check rack power, circuit rating, cooling and inlet temperature against the customer's data-centre spec. ASHRAE and TIA-942 figures are not confirmed; quote none.
3. Lifting: use a server lift or the number of people the vendor manual states.
4. ESD: wear a grounded wrist strap for open-chassis work.
5. Labelling: label both ends of every cable, each power feed and each asset.
6. Go/no-go before power-on: rows 17 and 18 signed, rack fixed, cables labelled, the customer's named person present, power-off procedure known. The delivery lead says go. Any no stops the work.

## 4. Incident response

Grades use the P1 to P4 scheme in snapshot A. Times are proposed; a signed SLA overrides them.

| Grade | Meaning | Who is told | How fast |
|---|---|---|---|
| P1 | Data or a key exposed; a wrong write reached a customer system; anyone hurt | Customer's named contact, founder, security owner | At once by phone; in writing the same day |
| P2 | A control failed or service is down; no known exposure | Customer's contact, security owner | Same working day |
| P3 | Degraded service, or a wrong answer a person caught | Delivery lead | Next working day |
| P4 | Question or cosmetic fault | Ticket owner | Monthly report |

Steps: contain, tell, preserve logs, fix through a change request, call the customer back at closure. P1 and P2 get a root-cause note.

Breach notice to a regulator is the customer's duty. Ours is to tell them at once so they can meet it. Their lawyer decides what is notifiable.

| Country | Customer's window (snapshot C) | Our duty |
|---|---|---|
| Malaysia | Commissioner within 72 hours; affected people within 7 days after that | Report promptly, as the contract must require |
| Singapore | Regulator within 3 calendar days of assessing a breach as notifiable | Tell the client without undue delay |
| Indonesia | Report within 3x24 hours under GR 33, once in force | Notify at first opportunity. Reach over foreign processors: not confirmed |

## 5. Never at a customer site

1. Never bind a vault, engine or database port to a LAN or public address.
2. Never add a script that unseals the vault.
3. Never put a secret in git, a ticket, a chat, a log or a command line.
4. Never switch authentication off to make something work.
5. Never weaken a refusal to make a query pass.
6. Never change a model, prompt or data source in production without a change request.
7. Never copy customer data to a personal device or an AI tool outside the safe path.
8. Never do electrical work without the licence the country requires.
9. Never power on before the go/no-go.
10. Never restore over a live vault or database, or delete logs after an incident.

## What is measured and what is assumed

- Measured: the 19 checks, frameworks and notice windows come from snapshot C; the four controls from `NETIE.md`.
- Measured: one of 25 registered actions is invocable (snapshot E), so the controls are incomplete.
- Assumed: the "who signs" column, severity meanings and response times are our proposals.
- Assumed: lifting, ESD and labelling are house rules, not a cited standard.
- Not confirmed: ASHRAE and TIA-942 details, the Indonesian electrical licence, and GR 33's reach outside Indonesia.
- No incident, install or go-live has happened.

## Sources

- `docs/bin/research-2026-12/C-compliance-legal-finance.md` (snapshot C)
- `docs/bin/research-2026-12/A-company-structure.md` (snapshot A)
- `docs/bin/research-2026-12/E-platform-catalogue.md` (snapshot E)
- `NETIE.md` sections 3 and 4; `dms/docs/DEPLOY.md`; `Cortex/CLAUDE.md` section 5
