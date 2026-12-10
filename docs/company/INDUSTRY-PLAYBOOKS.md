# Industry playbooks

Owner: solution lead
Status: draft

Five short playbooks for the industries Netie plans to approach first. Each has the same shape: who buys, what to look for, which rules apply and what would stop the deal. Netie has sold to none of them. Each playbook ends by saying which lines are evidence from a snapshot and which are our judgement. This is not legal advice; a lawyer confirms any rule before it goes into a contract.

The first offer is always the read-only field assessment at a fixed fee (SERVICE-CATALOGUE.md), scoped as stated.

## 1. Electronics and semiconductor manufacturing (Penang, Kulim)

- **Who buys:** operations director, head of test or quality engineering, finance controller.
- **Repeat work first:** review packs, minutes and follow-ups, maintenance tracking, purchase order preparation, shift and test-floor reports.
- **Data and safety:** product and process data stays inside the plant, so plan for an AI server on site. Electrical work only by a competent person certified by the energy regulator (snapshot C).
- **Rules (snapshot C):** the personal data law binds a processor directly on security. The buyer must report a breach within 72 hours, so the contract will require us to tell them at once.
- **Entry route:** referral, industry events (MARKETING-PLAN.md), the founder's IC background.
- **First offer:** assessment of one engineering or operations team.
- **Stops the deal:** vendor onboarding and contract templates we lack (SIMULATIONS.md gaps 2 and 3); the plant's own customer agreements barring outside access; the manufacturing solution grant is closed (snapshot B).
- **Evidence (snapshot B):** approved E&E manufacturing investment of RM40.8b, up 85.3% in the nine months covered; ranked first. **Judgement:** buyer roles, task list, stop list. The snapshot has no Kulim figure.

## 2. Banking and insurance

- **Who buys:** head of operations or delivery. Technology risk and procurement both sign.
- **Repeat work first:** review-pack checks, committee minutes, follow-up chasing, report packs.
- **Data and safety:** the bank keeps control of its data and keys. Customer data stays out of phase one.
- **Rules (snapshot C):** Malaysia's central bank technology risk policy sets vendor contract terms: regulator access, sub-contracting notice, secrecy, backup, uptime, exit and data recovery, incident notice, recognised standards. Critical systems need change notice and source-code access. Its effective date is not confirmed. Singapore's AI risk guidelines keep the bank accountable for third-party AI.
- **Entry route:** under a prime that already passes the bank's vendor checks (SIMULATIONS.md, simulation 2).
- **First offer:** assessment that touches no customer data.
- **Stops the deal:** no recognised standard, no insurance, no reference, and a key vault not hardened for production (gaps 7 and 8).
- **Evidence:** the central bank says AI adoption is gaining momentum; its feedback statement drew 113 respondents (snapshot B). **Judgement:** buyer roles, task list, no-bid as prime vendor.

## 3. Public sector and government-linked companies

- **Who buys:** the agency's ICT or digital division through procurement; in a government-linked company, the operations or transformation head.
- **Repeat work first:** minutes, correspondence tracking, report packs, tender document checks.
- **Data and safety:** assume data stays on the buyer's site. Government is a critical sector under the cyber security law (snapshot C).
- **Rules (snapshot C):** AI consulting is not a licensed service under that law. Public buyers increasingly ask vendors for cyber insurance before a bid.
- **Supplier registration (snapshot B):** Malaysian government ICT tenders need Ministry of Finance registration under codes 210101 to 210107. Code 210104 is software and system development, customisation and maintenance. Code 210106 is data management. The procurement portal charges 0.4% per invoice, capped at RM4,800. We hold none, so every tender is a no-bid until we do.
- **Entry route:** register, then the bid desk (OUTBOUND-PIPELINES.md). Until then, subcontract under a registered prime.
- **First offer:** a quotation-sized assessment, not a tender-sized build.
- **Stops the deal:** `eligible` is no; a track-record requirement; rules on Bumiputera status, agency panels and construction-board registration, all not confirmed (snapshot B).
- **Evidence:** codes, fee, and public services as a priority sector in the national AI plan (snapshot B). **Judgement:** buyer roles, task list, the small-quotation route.

## 4. Data-centre operators and builders

- **Who buys:** operations head at an operator; project or commissioning manager at a builder.
- **Repeat work first:** commissioning check packs, shift and incident reports, maintenance tracking, contractor document checks.
- **Data and safety:** tenant data is never in scope. Electrical work only by licensed persons (snapshot C). Published power and cooling standards were not confirmed, so use the operator's own specification.
- **Rules:** whether an operator is a critical sector under the cyber security law is not confirmed.
- **Entry route:** subcontractor to a builder or integrator; events.
- **First offer:** assessment of operations paperwork, or a site survey for one AI server room.
- **Stops the deal:** work is infrastructure-heavy and goes to large contractors; licences and insurance we do not hold.
- **Evidence (snapshot B):** data centres and cloud drew RM123.5b across 86 projects, 35.2% of approved investment; Johor led at RM99.7b. The snapshot calls this a large, infrastructure-heavy third option. **Judgement:** everything else.

## 5. Logistics and ports

- **Who buys:** operations head, documentation or customs manager, finance lead for billing and claims.
- **Repeat work first:** shipping document checks, exception follow-ups, daily operations reports, claims packs.
- **Data and safety:** read-only first. Operational systems are written to only after the buyer's security team signs off.
- **Rules (snapshot C):** shipping records cross borders, so record where data sits and the transfer basis. Whether transport is a critical sector is not confirmed.
- **Entry route:** referral, events, a generic business address with a recorded basis.
- **First offer:** assessment of one documentation team.
- **Stops the deal:** no evidence of demand; thin margins; integration before trust exists.
- **Evidence:** almost none. Snapshot B has no logistics or port figure and does not rank this industry. It notes only that the national AI office lists transportation among six applied sectors. **Judgement:** the whole playbook. Test it with five conversations first.

## What is measured and what is assumed

- Measured: nothing. No meeting, quote or deal exists in any of the five.
- From sources: every figure is snapshot B and every rule is snapshot C. Both are dated research, not current law.
- Assumed: buyer roles, repeat-work lists, entry routes and stop lists in all five.
- Not confirmed: the technology risk policy's effective date, and critical-sector status for data centres and transport.
- Weakest section: logistics and ports. It has no market evidence.

## Sources

- docs/bin/research-2026-12/B-market-malaysia.md (snapshot B)
- docs/bin/research-2026-12/C-compliance-legal-finance.md (snapshot C)
- [SIMULATIONS.md](SIMULATIONS.md), [SERVICE-CATALOGUE.md](SERVICE-CATALOGUE.md), [OUTBOUND-PIPELINES.md](OUTBOUND-PIPELINES.md)
- `Netie-AI/landing`, `lib/services.ts` (repeat-work examples)
