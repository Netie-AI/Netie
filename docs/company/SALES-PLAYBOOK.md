# Sales playbook

Owner: account lead
Status: draft

This page says who Netie sells to, how a lead is qualified, which pipeline stages the code uses, and how to answer a cost-focused buying committee without inventing proof. Netie has no paying customer yet, so nothing here has been tested on a real deal. It is not legal or tax advice.

## 0. What we sell, in one line

Netie is an AI consulting company that changes how a whole company works with AI agents:
agents prepare the work, a person approves, then it goes out. It is sold as one bundle. A
good example needs two or more systems, or removes work someone repeats every week. The
fixed-fee services in `SERVICE-CATALOGUE.md` are how that gets installed at a customer.

Second door, decided on 2026-12-26 and not sold yet: engineering agents, built for one team's
hard parts, old code or machine software. Lead with a live demo. No basic drafting. State a
measured result with its sample size, never "top-tier accuracy". `NETIE.md` section 1 has
both doors and the list of what Netie is not. Say none of these: "Excel clean-up", "one-page
website", "data finder", "hire me", or that a buyer's staff used AI in secret.

## 1. Who we sell to

- Fit line on the landing page: "For operations, finance and delivery leaders at companies of 500 people or more in Singapore, Malaysia and Indonesia."
- Buying roles: operations leaders (own the repeat work), finance leaders (own the number), delivery leaders (own review packs and minutes).
- First industries, as ranked in snapshot B:
  1. Electronics and semiconductor manufacturing in Penang and Kulim. Reason: approved E&E manufacturing investment rose 85.3% in the nine months covered, Penang is a leading state, and the founder has an IC background.
  2. Banking and insurance in Kuala Lumpur and Singapore. Reason: the central bank reports AI adoption gaining momentum with a governance focus, which suits a human approval step.

Detail per industry is in INDUSTRY-PLAYBOOKS.md.

## 2. Qualification checklist

All five must be yes before a proposal is written.

| Test | Ask this |
|---|---|
| 500+ staff | "How many people work in the company?" |
| A budget owner | "Who signs the purchase order for a fixed-fee phase?" |
| A named repeat-work problem | "Which task does your team repeat every week, and roughly how many hours does it take?" |
| Data we can reach read-only | "Can your IT team create read-only accounts for us that they can switch off?" |
| A sponsor | "Who signs off the ranked task list at the end?" |

## 3. Pipeline stages

The stages are `STAGES` in `outbound.py`. The code moves a prospect on the first draft and the first send. A person makes every later move with `outbound stage`; those exit criteria are our rule, not code.

| Stage | Exit criterion | Moved by |
|---|---|---|
| new | A first touch is drafted | Code |
| drafted | An approved touch is sent, or sent by hand and recorded | Code |
| contacted | The prospect replies. An opt-out goes to suppressed | Person |
| replied | A first meeting is booked | Person |
| meeting | The buyer asks for a written quote | Person |
| proposal | A purchase order (won) or a written no (lost) | Person |
| won | End. Go to contract handover (PROCESS-MAP.md) | Person |
| lost | End | Person |
| suppressed | No exit. Set only by `outbound suppress` | Code |

## 4. The first meeting (30 minutes)

| Minutes | Topic |
|---|---|
| 0 to 5 | Their week: which work repeats |
| 5 to 15 | One task: who, how often, how long, which data |
| 15 to 20 | How we work: read-only first, a person approves, every run is logged |
| 20 to 25 | Qualification questions still open |
| 25 to 30 | The one ask |

The one ask is a field assessment: two to three weeks, fixed fee, read-only. The buyer receives a work map, a ranked task list with a business case per task, and a data access and security plan (landing page).

## 5. Objections and honest answers

Where we have no proof, the answer says so and offers something else.

| Objection | Honest answer |
|---|---|
| No reference customers | True, none. We offer a small test: a fixed-fee, read-only assessment. Build acceptance is tied to an evaluation set agreed before work starts |
| Four people | True. Phases are short, one purchase order each. Code, steps, checks and runbooks are handed over |
| Why not a big consultancy? | We cannot show we are better or cheaper. If you need insurance and certificates today, choose one, or have us work under it. We offer a fixed fee and open-source code |
| Why not a cheap chatbot subscription? | If chat is the need, buy one; snapshot B lists one at S$4,200 or S$5,800. We scope one repeat task with its data, an approval step and a log |
| Data leaving the building | Phase one uses read-only accounts you can switch off. Later, models run on your servers or in your cloud region. Our key vault is not hardened for regulated production (SIMULATIONS.md) |
| Vendor lock-in | You own the work. The tools are open source, code and runbooks are handed over, and hardware stays your asset |
| What if you disappear? | A real risk at this size, and we hold no insurance. Your exposure is one phase, paid at milestones you sign, with an exit and data-return clause (LEGAL-PACK.md) |
| Grant co-funding | Perhaps. We hold no grant status today. See section 7 |

## 6. Pricing model

1. Each phase is a fixed fee on one purchase order, quoted in writing after the briefing.
2. The build is paid at milestones the buyer signs: order, first assistant live, acceptance.
3. Hardware is quoted at cost plus a stated handling fee, or the buyer buys it direct from the vendor we specify.
4. The price floor is kept off this public repo (DR-0003 rule 7). The founder decides price.

## 7. Funding hooks a buyer can use

All rows are snapshot B. Never promise a grant; the agency confirms.

| Scheme | What it offers | Status in the snapshot |
|---|---|---|
| MDEC MDCG | Vendor applies with the buyer as end-user partner. Up to 50% of project cost for a local-owned vendor, cap RM1m | not confirmed: no current window shown. Needs Malaysia Digital status, which we do not hold |
| MDEC MDAG-AI | Up to 70% or RM2m | closed |
| MDEC MDSG-MFG | Up to 70% or RM75k | closed |
| MIDA DIAF-ESG | Excludes AI and automation | closed |
| HRD Corp levy | Training is levy-claimable if we register as a training provider | open, a standing registration. We are not registered |
| Singapore EDGE | Up to 50% for non-SMEs, cap S$100k a year | open. Whether the vendor must be Singapore-registered is not confirmed |
| Singapore Enterprise Compute Initiative | 70% of consultancy, up to S$105k | not confirmed: window not stated. Pre-qualified partners only |

## 8. Bid or no-bid

The six questions are `TENDER_QUESTIONS` in `outbound.py`.

| Question | Yes means |
|---|---|
| buyer_known | We have spoken to someone at the buyer |
| scope_fits | At least 70 percent of scope is a listed Netie service |
| eligible | We hold every mandatory registration and document |
| can_staff | Named people are free for the delivery window |
| reference_ok | We can meet the reference or track-record requirement |
| margin_ok | Price to win still clears our floor |

Rule: not eligible is always no-bid. Otherwise bid at five of six or better.

## What is measured and what is assumed

- Measured: stage names, the two automatic moves and the bid rule are in `outbound.py` and its tests.
- From sources: fit line, deliverables and pricing are the landing page. Ranking and funding rows are snapshot B. The MIDA automation grant is also not confirmed there.
- Assumed: the checklist, the agenda, the person-moved exit criteria and every objection answer. No real buyer has heard them.
- Not held today: reference customers, insurance, certificates, grant status, a written price floor (SIMULATIONS.md gaps 1, 4 and 8).
- Open: the landing page gives the assessment as two to three weeks in one place and two weeks in another.

## Sources

- docs/bin/research-2026-12/B-market-malaysia.md (snapshot B)
- `Netie-AI/landing`: `lib/services.ts`, `app/services/page.tsx`
- [exposure/src/netie_exposure/outbound.py](https://github.com/Netie-AI/Netie/blob/main/exposure/src/netie_exposure/outbound.py)
- [SIMULATIONS.md](SIMULATIONS.md), [LEGAL-PACK.md](LEGAL-PACK.md), [PROCESS-MAP.md](PROCESS-MAP.md)
- [DR-0003](../decisions/DR-0003-services-line-handbook-and-rendered-site.md)
