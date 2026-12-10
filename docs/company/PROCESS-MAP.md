# Process map

Owner: founder
Status: draft

This page lists the end-to-end processes Netie runs: four operating processes and one planning loop. Each has a purpose, stages, gates, the document each gate produces and the hat accountable. No new document type is invented. A gate has three outcomes: go, redirect or stop, and a stop is not a failure (snapshot A).

## 1. Market to lead

Purpose: turn public work into leads whose source can be shown. Accountable: account lead.

Stages: publish -> reach out -> take in the briefing request -> hand to qualify.

| Gate | Entry | Exit | Document |
|---|---|---|---|
| Post approval | A draft built only from facts with a public source | The claims gate passed and the founder approved it | Outbox draft (PRD-002) |
| Touch approval | The prospect has a source that can be shown, and a personal opener is written | A named approver on that one message, and the address is not suppressed | Touch record and `outbound report` (PRD-003) |

The rules live in PRD-002 and PRD-003 in `Software Blueprint/Exposure/`. Posting and sending are off by default. No bought lists, no scraping, no LinkedIn automation. PRD-003 says the first live send still needs a sender identity, a sending mailbox, mail authentication on the domain and the founder's go.

## 2. Lead to cash

Purpose: one qualified lead becomes a signed phase that is delivered, accepted and paid. Exactly four gates.

| Gate | Entry | Exit | Document | Accountable |
|---|---|---|---|---|
| 1. Qualify | A lead from intake or referral | It fits: company size, budget owner, named problem | Qualify checklist | Account lead |
| 2. Bid or no-bid | A qualified lead or a tender notice | A written go or no-go. For a tender, the six questions in PRD-003; not eligible is always no-bid | Bid record, then proposal and statement of work (SOW) | Founder |
| 3. Contract handover | Signed contract and purchase order | Handover meeting held. Scope, acceptance criteria and risks read out. The delivery lead takes command | Handover pack | Delivery lead |
| 4. Phase acceptance | Phase deliverable and evidence ready | The customer signs acceptance against the fixed evaluation set. Only then is the invoice sent | Acceptance certificate, then invoice | Founder; finance and admin for the invoice |

The size test in gate 1 is the landing site's fit line: 500 people or more. Accountability follows the RACI in snapshot A. The phases between gates 3 and 4 are in DELIVERY-METHOD.md.

## 3. Idea to release (open-source products)

Purpose: a product idea becomes a release whose claims can be shown. Accountable: founder for both gates, solution lead for the review. Two gates and one technical review, mapped onto the tiers in `DOCUMENT_SYSTEM.md`.

| Step | Entry | Exit | Existing document |
|---|---|---|---|
| Concept gate | A problem and a buyer. A white paper (Tier 2) if the thesis is new | The PRD is accepted at the betting table and an epic is opened with an appetite | PRD (Tier 3), epic (Tier 6) |
| Technical review | Tickets under the epic are built, each verified by a different run | Architecture and trust boundaries match the code. A choice that is expensive to reverse has a record | TAS (Tier 4), DR (Tier 5), tickets (Tier 7) |
| Availability gate | Review passed | The epic's acceptance assertion is green, the full corpus is rerun with nothing valid refused, every public claim traces to a passing gate | `STATUS.md` (Tier 1) |

Snapshot A asks for a security note at availability. Under the law that is the trust-boundary section of the TAS, not a new file. `STATUS.md` says "Nothing is sellable yet", so no product counts as available for sale.

## 4. Issue to resolution

Purpose: every customer issue is logged, owned, fixed and confirmed. Accountable: delivery lead. Not needed until the first customer is live.

Stages: intake -> handling -> closure -> verification.

1. One queue for every issue, whatever channel it came by.
2. Four severity grades, P1 to P4. Targets are agreed in the SOW (see DELIVERY-METHOD.md).
3. One named owner per ticket.
4. A product defect becomes a ticket under a live epic. A request for more work goes to lead to cash.

| Gate | Entry | Exit | Document |
|---|---|---|---|
| Closure | The fix is applied | Customer callback done: the customer confirms it is fixed | Ticket record |
| Verification (P1 and P2) | The ticket is closed | Root cause and prevention are written down | Root-cause note. A reusable lesson becomes a Netie-KB finding |

Open question: where the queue lives. Customer details must not enter a public repo (DR-0003 rule 7).

## 5. Strategy to execution

Purpose: keep direction and the next twelve months on two pages. Accountable: founder.

Stages: one-page three-year plan -> one-page twelve-month plan -> quarterly review.

| Gate | Entry | Exit | Document |
|---|---|---|---|
| Quarterly review | The quarter's pipeline, cash and in-flight epics | Each bet gets go, redirect or stop | The `Now / Next / Later` block in `STATUS.md` is updated |

The two plan pages have no slot in the law today. `DOCUMENT_SYSTEM.md` deliberately skips quarterly OKRs and says not to create a roadmap document. Tier 1 is the `Now / Next / Later` block, with no dates. The founder can choose:

1. Add no plan page. Direction already lives in `NETIE.md` (Tier 0) and WP-001 (Tier 2).
2. Keep twelve-month commercial targets as a reference page in `docs/company/`, with no feature list. But `OPERATING_MODEL.md` treats a page with dates in its body as history.
3. Amend the law with a decision record that allows one plan page.

Until then this is an open question, and the review updates `STATUS.md` only.

## Summary

| Process | Huawei public analogue | Netie minimum version |
|---|---|---|
| Market to lead | MTL, which feeds LTC | Exposure pack: approved posts and capped, approved outreach |
| Lead to cash | LTC: leads, opportunities, contract execution | Four gates on a fixed-fee phase with one purchase order |
| Idea to release | IPD: six stages, four decision checkpoints, technical reviews | Two gates and one review on the existing tiers |
| Issue to resolution | ITR: intake, handling, closure, verification | One queue, four grades, customer callback, root-cause note for P1 and P2 |
| Strategy to execution | DSTE: a multi-year plan plus an annual plan | Two one-page plans and a quarterly review; placement open |

## What is measured and what is assumed

- Measured: nothing. No lead, deal, release for sale or customer ticket has passed these gates.
- From sources: the analogue column and stage names come from snapshot A. Its LTC, ITR and DSTE facts rest on practitioner articles.
- Assumed: each Netie minimum version, and the gate 1 tests, are judgement calls in snapshot A.
- Assumed: placing the security note in the TAS is this page's reading of the law.
- Not confirmed: whether Netie holds the registrations a tender needs (PRD-003).
- Open: where the two plan pages and the customer ticket queue live.

## Sources

- docs/bin/research-2026-12/A-company-structure.md (snapshot A)
- [Internal/Rules/DOCUMENT_SYSTEM.md](../../Internal/Rules/DOCUMENT_SYSTEM.md)
- [Internal/Workflow/OPERATING_MODEL.md](../../Internal/Workflow/OPERATING_MODEL.md)
- [NETIE.md](../../NETIE.md) and [STATUS.md](../../STATUS.md)
- [PRD-002](../../Software%20Blueprint/Exposure/PRD-002-organic-public-exposure.md) and [PRD-003](../../Software%20Blueprint/Exposure/PRD-003-outbound-pipeline.md)
- [docs/decisions/DR-0003-services-line-handbook-and-rendered-site.md](../decisions/DR-0003-services-line-handbook-and-rendered-site.md)
- `lib/services.ts` in the landing repo (the fit line)
