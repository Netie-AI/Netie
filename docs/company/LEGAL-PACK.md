# Legal pack

Owner: founder
Status: draft

This page is a checklist for a lawyer. It lists the contracts Netie needs, the points each must cover to match how Netie works, and the extra terms a bank will require. It contains no contract wording and is not legal advice. No document here exists as a reviewed template yet.

## The contract set

The named hat prepares the first draft and the commercial inputs, with an AI agent if useful. A Malaysian or Singapore qualified lawyer must review every document before first use.

| Document | Purpose | When | Who drafts (lawyer reviews) |
|---|---|---|---|
| NDA | Protect both sides before details are shared | Now | Founder |
| MSA | Standing terms: liability, IP, data, exit | Now | Founder |
| SOW | One engagement: phases, fees, acceptance test | Now | Solution lead |
| IP and licence terms | Who owns what; open-source parts | Now, inside the MSA | Solution lead |
| DPA | Processor duties for personal data | First customer | Security owner |
| SLA | Response and uptime promise for managed operation | First customer | Delivery lead |
| Change request | Controlled change to scope, model, prompt or data | First customer | Delivery lead |
| Acceptance certificate | Signed proof a phase passed | First customer | Solution lead |
| AI clauses rider | AI-specific duties a buyer adds | First customer | Security owner |

"When" follows the document inventory in snapshot A. The rider is not in that inventory. Snapshot C wants the whole set ready before the first bank or government-linked deal.

## Clause checklist for the MSA and SOW

The lawyer turns each point into wording. Each point says where it belongs.

| # | Point to cover | Where |
|---|---|---|
| 1 | Fixed fee per phase, one purchase order, payment at signed milestones | SOW |
| 2 | Acceptance of a phase is tied to a fixed evaluation set and pass mark agreed before the build, including cases where the assistant must refuse | SOW |
| 3 | A named person at the customer approves anything an assistant sends or writes. Netie does not remove that step | MSA, SOW |
| 4 | No training of models on customer data. The lawyer checks this also holds for any model provider used | MSA |
| 5 | Logs of prompts, tool calls and approvals are kept and are returned to the customer | MSA |
| 6 | The customer keeps control of its data and its keys. Data location and any transfer basis are recorded | MSA, DPA |
| 7 | A change to model, prompt, data or scope is a change request: written, evaluation set rerun, customer approval | MSA, SOW |
| 8 | Liability cap, and what sits outside it | MSA |
| 9 | Exit: data return, deletion, handover of runbooks, and how long Netie helps | MSA |
| 10 | Breach and incident notice to the customer at once, to fit the 72-hour, 3-day and 3 x 24-hour windows | DPA |
| 11 | Sub-processors: list, notice and approval | DPA |
| 12 | Who is the controller and who is the processor | DPA |
| 13 | What the assistant is not: no promise of error-free output; the customer's approver decides | MSA |
| 14 | Electrical work on site is done only by a locally licensed person | SOW |

Points 10 to 12 follow the processor rules in snapshot C, and point 14 its electrical licensing facts. Point 13 is our own addition.

## Extra terms a bank will require

From snapshot C, BNM RMiT and MAS. The RMiT effective date is not confirmed. BNM outsourcing policy and MAS technology risk and outsourcing rules were not read.

| Term | Source |
|---|---|
| Regulator access to the vendor | RMiT 10.48 |
| Notice before sub-contracting | RMiT 10.48 |
| Secrecy of customer information | RMiT 10.48 |
| Disaster recovery and backup | RMiT 10.48 |
| Uptime SLA | RMiT 10.48 |
| Exit and data recovery | RMiT 10.48 |
| Prompt incident notice | RMiT 10.48 |
| Recognised standards and staff certificates | RMiT 10.48 |
| Change notice and source-code access for critical systems built by a third party | RMiT 10.12 |
| The bank keeps control of data and keys | RMiT 10.52 |
| Assurance from the vendor on third-party AI; the bank stays accountable | MAS AI risk guidelines (issued, in transition) |

Our honest position: we hold no recognised standard or staff certificate today. See [COMPLIANCE-ROADMAP.md](COMPLIANCE-ROADMAP.md).

## Open-source licence position

Netie products are not all open source. Checked 2026-12-27: Cortex and OpenVault are Apache-2.0; DMS is public with no licence, so nobody else has a right to use it; Crew and Deck Engine are private. Under [DR-0002](../decisions/DR-0002-adopt-and-rebrand-permissive-upstreams.md), which is still "proposed", Netie forks only upstreams with a permissive licence and keeps each LICENSE, NOTICE and copyright line unedited. A fork carries an attribution file and a non-endorsement line.

What this means for a customer contract, for the lawyer to confirm:

1. Netie cannot give a customer exclusive ownership of upstream code, or change its licence. The customer receives it under the upstream licence.
2. The contract should separate three things: open-source components under their own licences, work made for the customer (prompts, configurations, evaluation sets, connectors), and customer data.
3. Each SOW should attach a list of open-source components and their licences.
4. The fee is for services. The products are not sellable yet, so no product licence fee is quoted.
5. Warranty and IP indemnity for open-source parts need the lawyer's attention. DR-0002 records that counsel review is not done.

## Reference clause sets for the lawyer

Starting points listed in snapshot C. None is written for Malaysian or Singapore law.

1. EU model contractual AI clauses, in high-risk and light versions with commentary.
2. SCL AI Clauses Project (UK), free.
3. Australian DTA model AI clauses: approval before AI use, output quality checks, record keeping.
4. ASEAN model contractual clauses, as one basis for cross-border data transfers.

Links are in snapshot C.

## What is measured and what is assumed

- Measured: nothing. No lawyer has reviewed this page and no contract has been signed.
- Assumed: the clause checklist. It reflects how Netie plans to work, not a negotiated deal.
- Assumed: "when" for IP terms and the AI rider. Snapshot A does not list them separately.
- Not confirmed: the RMiT effective date and the bank rules not read.
- DR-0002 is proposed, not accepted. The licence position can change.

## Sources

- docs/bin/research-2026-12/C-compliance-legal-finance.md
- docs/bin/research-2026-12/A-company-structure.md
- docs/decisions/DR-0002-adopt-and-rebrand-permissive-upstreams.md
- Netie-AI/landing repo, lib/services.ts (service and payment wording)
