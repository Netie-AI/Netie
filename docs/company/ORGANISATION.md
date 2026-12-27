# Organisation

Owner: founder
Status: draft

This page says how a four-person company with AI agents is organised: which hats exist, what each hat owns, and who decides what. It is modelled on the publicly documented management processes of large technology companies (IPD, LTC, ITR) and scaled down to four people (snapshot A). It was written before the first customer, so correct it after the first real engagement.

## The idea in five lines

1. Roles are hats, not headcount. Four people wear six hats.
2. Every deal gets a customer team of three hats: account lead (AR), solution lead (SR) and delivery lead (FR).
3. Every deal has one sponsor. The sponsor is the founder hat.
4. AI agents draft. A named person approves anything that is sent, priced, signed or written to production.
5. The person who built a deliverable does not sign its acceptance on the same deal.

The three-hat team copies the account, solution and fulfilment triangle in the public lead-to-cash model. The account role leads early, the solution role leads the bid, the fulfilment role leads delivery, and a sponsor settles conflicts between them (snapshot A; the source there is a practitioner article, not official company material).

## Hats

| Hat | Owns | An AI agent may draft | Only a named person may approve |
|---|---|---|---|
| Founder (sponsor) | Direction, scope, price, the final yes on bids and contracts | Strategy pack, decision record drafts | Price, bid or no-bid, contract signature, public claims |
| Account lead (AR) | The customer relationship, the pipeline, collecting cash | Lead research, pipeline hygiene, outreach drafts | Every message sent to a prospect or customer |
| Solution lead (SR) | The proposal, the architecture, the evaluation set | Proposal, statement of work (SOW) and architecture drafts | Scope and acceptance criteria in a SOW |
| Delivery lead (FR) | The engagement plan, delivery, the runbook | Status reports, runbook drafts | Go-live recommendation, every status report sent out |
| Finance and admin | Invoices, collection tracking, cash forecast | Invoice drafts, overdue lists | Every invoice issued and every payment made |
| Security owner | Access register, security policy, AI system inventory | Evidence collection, questionnaire answers | Access grants, security sign-off |

The agent column follows snapshot A. The approval column is this page's reading of line 4 above. Snapshot A also lists a support owner hat. At four people it sits with the delivery lead until a customer is in managed operation.

`OPERATING_MODEL.md` Part 6 names four roles in the software layer: CEO, marketing specialist, technical specialist and agent-coordination builder. Those are the four people. This page adds the hats they wear on a deal. No file read for this page says which person holds which hat. That is an open question for the founder.

## Rules

1. One person may hold several hats, and different hats on different deals.
2. The builder does not sign acceptance on the same deal. A different person checks the evidence before it goes to the customer. This is `NETIE.md` section 5 rule 3 (the adversary is never the verifier) applied to people.
3. The sponsor settles any conflict inside the customer team. Nobody else overrules a hat on its own deal.
4. An agent never holds a hat. It works for the person who holds one, and that person answers for the output.

## Decision rights

| Decision | Proposes | Decides | Consulted |
|---|---|---|---|
| Price | Account lead | Founder | Finance and admin |
| Bid or no-bid | Account lead | Founder | Solution lead, delivery lead, finance and admin |
| Contract signature | Account lead | Founder | Finance and admin; a commercial lawyer for the contract templates |
| Go-live | Delivery lead | The customer's named owner, after the security owner signs off | Solution lead |
| Production writes | An assistant or a person, as a request | A named person, through the approval step | Security owner |
| Public claims | Whoever drafts | Founder, after the claims gate passes | Account lead |

The price, bid and contract rows follow the lead-to-cash RACI in snapshot A, where the founder is accountable. Go-live, production writes and public claims are not in that RACI. Those three rows are this page's assumption, drawn from the safe path in `NETIE.md` section 4 and the approval gate in PRD-002. Price floors and signed contracts stay off this public repo (DR-0003 rule 7). This page is not legal advice.

## How this sits with the estate law

- **Work-in-progress limit.** Two epics in flight. `DOCUMENT_SYSTEM.md` Tier 6 counts only in-flight epics against the limit, and DR-0001 item 9 says "Concurrency stays the WIP law." A customer deal is not an epic, but it uses the same four people. DR-0003 says the services work is a third front that should displace an epic, not be added. This page reads that as: when a deal enters delivery, the founder says which in-flight epic moves to queued.
- **One decision layer.** DR-0001 keeps Cortex as the only plane-3 engine. Crew staffs work; Cortex decides what is true and what is allowed. Hats do not change that. An agent drafting for a hat runs under the same gates, and no hat gets its own orchestrator or its own approval tool outside the safe path.
- **Agents as crew, not a standing army.** DR-0001 item 9 says "Roles are skills. No million-agent standing army." There is no department of always-on agents behind a hat. An agent starts for one ticket or one draft and stops when the work is handed back.
- **Records.** Tickets stay in GitHub Issues. A hat's decision that crosses the threshold in `DOCUMENT_SYSTEM.md` Tier 5 is written as a decision record. This page adds no new document type.

## What is measured and what is assumed

- Measured: nothing. No deal has run through this structure. Netie has no paying customer yet.
- From sources: the three-role team, the sponsor and the hat-to-agent mapping come from snapshot A. Its lead-to-cash description rests on a practitioner article.
- Assumed: "hats not heads", the builder-does-not-accept rule and the agents-draft rule are judgement calls in snapshot A, not sourced facts.
- Assumed: the approval column and the go-live, production-write and public-claim rows.
- Open: which person holds which hat.
- Open: at four people the sponsor will often hold a team hat on the same deal. This page does not solve that conflict.
- DR-0003 is accepted (2026-12-24). DR-0001 is still marked proposed in its own file. `CLAUDE.md` already ranks DR-0001 second after `NETIE.md`.

## Sources

- docs/bin/research-2026-12/A-company-structure.md (snapshot A)
- [NETIE.md](../../NETIE.md), sections 3, 4 and 5
- [Internal/Rules/DOCUMENT_SYSTEM.md](../../Internal/Rules/DOCUMENT_SYSTEM.md), Tier 5 and Tier 6
- [Internal/Workflow/OPERATING_MODEL.md](../../Internal/Workflow/OPERATING_MODEL.md), Part 6
- [docs/decisions/DR-0001-one-decision-layer.md](../decisions/DR-0001-one-decision-layer.md), item 9
- [docs/decisions/DR-0003-services-line-handbook-and-rendered-site.md](../decisions/DR-0003-services-line-handbook-and-rendered-site.md)
- [Software Blueprint/Exposure/PRD-002-organic-public-exposure.md](../../Software%20Blueprint/Exposure/PRD-002-organic-public-exposure.md)
