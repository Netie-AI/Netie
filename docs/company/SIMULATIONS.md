# Simulations

Owner: founder
Status: draft

The founder asked for a company that is battle tested. It is not: no deal has been run and
no customer exists. This page is the honest substitute. It walks the process map against
four realistic situations on paper, to find where we would fail before a real buyer finds
it. Nothing on this page happened. No buyer on this page is real.

## SIMULATION method

1. Pick a buyer type from `INDUSTRY-PLAYBOOKS.md`.
2. Walk the four lead-to-cash gates in `PROCESS-MAP.md`, then the five delivery phases in
   `DELIVERY-METHOD.md`.
3. At each gate ask three things: what does the buyer ask for, do we have it today, who signs.
4. Every "we do not have it" becomes a row in the gap register at the bottom, with an owner
   hat and the event that makes us fix it.
5. Someone who did not write the run attacks it. The author never grades their own run
   (Netie-KB rule R-0003).

A run is finished when it has produced gaps. A run with no gaps was not attacked hard enough.

## SIMULATION 1 - Electronics manufacturer in Penang buys a field assessment

Invented buyer: a contract manufacturer with about 800 staff. The operations director loses
people-hours every week to review packs and meeting minutes. Data sits in spreadsheets and
a production system. Product data is commercially sensitive.

| Gate or phase | What the buyer asks for | What we have today | Result |
|---|---|---|---|
| Qualify | 500+ staff, a budget owner, a named problem | The checklist exists in `SALES-PLAYBOOK.md` | Pass |
| Bid or no-bid | Not a tender. Founder decides on fit and price | No written price floor per phase | Gap 1 |
| Contract | NDA, then MSA and SOW on their paper or ours | Checklists only. No lawyer-reviewed templates | Gap 2 |
| Vendor onboarding | Company profile, tax details, bank letter, e-invoice ability | Entity details are not recorded in this repo | Gap 3 |
| Funding hook | "Can a grant pay part of this?" | The co-funding route needs a status we have not applied for (snapshot B) | Gap 4 |
| Assess | Interviews and, with consent, screen recordings of staff | No consent form and no data processing agreement | Gap 5 |
| Acceptance | Signed findings and success numbers | No acceptance certificate template | Gap 6 |

Where it would stall: vendor onboarding and contract. The work itself is the part we can do.

## SIMULATION 2 - Bank in Kuala Lumpur wants an assistant for review packs

Invented buyer: a mid-sized bank. A delivery head wants review packs checked and minutes
drafted. Technology risk and procurement both have to sign.

The central bank's technology risk policy sets what a vendor contract must carry
(snapshot C): regulator access, notice of sub-contracting, secrecy undertakings, backup and
recovery, uptime service levels, exit and data return, prompt incident notice, and
compliance with recognised standards. For critical systems the bank also needs notice of
changes and source-code access, and it must keep control of its own data and keys.

| What the bank asks | Our honest answer today | Result |
|---|---|---|
| Source-code access | Yes. The products are open source | Strength |
| Bank keeps its data and keys | Yes by design: keys stay in a vault on the bank's side | Strength in design |
| Is the vault hardened for production? | No. Its own docs say routes carry no authentication and it needs a manual unseal after every restart (snapshot E) | Fail |
| Recognised security standard | None held. All are planned (`COMPLIANCE-ROADMAP.md`) | Fail |
| Professional indemnity and cyber insurance | None | Fail |
| Uptime service level and recovery test | No run team, no tested restore | Fail |
| Reference customer | None | Fail |

Decision: no-bid as the prime vendor. Two routes stay open. First, work under a prime that
already passes the bank's vendor checks. Second, offer the read-only field assessment,
which touches no customer data and needs no production system.

## SIMULATION 3 - Singapore agency publishes a quotation request

Invented notice: an agency asks for an AI assistant pilot through the government
procurement portal. The bid desk runs the six questions in `OUTBOUND-PIPELINES.md`.

| Question | Answer | Why |
|---|---|---|
| buyer_known | No | We have never spoken to this agency |
| scope_fits | Yes | Assistant with an approval step is a listed service |
| eligible | No | A foreign company can hold a portal ID (snapshot B). Whether a bid without a Singapore entity is accepted is not confirmed (snapshot C). Unknown counts as no |
| can_staff | No | The named people have other commitments in the delivery window |
| reference_ok | No | No track record to cite |
| margin_ok | Yes | Assumed |

Score 2 of 6 and not eligible. The pack returns `no_bid` (`tender_decide` in
`exposure/src/netie_exposure/outbound.py`). The useful output is the list of what would
turn each "no" into a "yes".

## SIMULATION 4 - One month of outbound

The plan in PRD-003: 15 approved touches a working day for 20 working days, 300 in total.

| Step | Needs | Have today | Result |
|---|---|---|---|
| Prospect list | 300 contacts, each with a source we can show | None loaded. The store is empty | Gap 9 |
| Personal opener | One sentence per prospect from a public page | An agent can draft these. A person must check them | Workable |
| Sender identity | Name, legal entity, postal address, reply address | Not set. The pack refuses to draft without all four | Gap 10 |
| Sending mailbox | A provider whose terms allow this use, on a domain with sender authentication | Not chosen. The current mailbox provider bans bulk cold email (PRD-003) | Gap 11 |
| Named sender may sell | Employment contract and work pass allow it | Not checked | Gap 12 |
| Approval | 15 approvals a day by a named person | About fifteen minutes a day. No blocker | Workable |
| Landing page in the message | `netie.ai/services/` loads and matches the message | Checked live for DR-0003. It loads and states the fixed fee per phase | Pass |
| Measure | Replies and meetings counted | `outbound report` counts stages. Replies are entered by hand | Workable |

Verdict: the pipeline code is ready and the business around it is not. Gaps 10 to 12 block
the first live send.

## Gap register

| # | Gap | Found in | Owner hat | Fix when |
|---|---|---|---|---|
| 1 | No written price floor per phase | Sim 1 | founder | Before the first quote. Keep it off this public repo |
| 2 | No lawyer-reviewed NDA, MSA, SOW | Sim 1, 2 | founder | Before the first briefing turns into a proposal |
| 3 | Entity, tax and bank details not on record for vendor forms | Sim 1 | finance and admin | Now |
| 4 | No vendor status for grant co-funding | Sim 1 | account lead | When the first buyer asks about funding |
| 5 | No consent form or data processing agreement | Sim 1 | security owner | Before any assessment that records staff |
| 6 | No acceptance certificate template | Sim 1 | delivery lead | Before the first SOW is signed |
| 7 | Vault not hardened for a regulated buyer | Sim 2 | solution lead | Before any production deployment of the vault |
| 8 | No recognised standard, no insurance, no reference | Sim 2 | security owner | First regulated or public-linked prospect |
| 9 | No prospect list with provable sources | Sim 4 | account lead | Now |
| 10 | Sender identity not set | Sim 4 | founder | Before the first draft |
| 11 | No sending mailbox and domain chosen | Sim 4 | founder | Before the first live send |
| 12 | Named sender's right to sell not checked | Sim 3, 4 | founder | Before the first live send |

## What is measured and what is assumed

- Measured: the outbound pack refuses to draft without a full sender identity and returns
  `no_bid` when `eligible` is false. Both are covered by `exposure/tests/test_outbound.py`.
- Measured: `netie.ai/services/` loaded and stated the fixed fee per phase when DR-0003 was written.
- Measured in the repos: the vault's own documents state the limits quoted in simulation 2.
- Assumed: every buyer, every buyer question and every "pass". No real buyer has been asked.
- Assumed: that vendor onboarding is where a first deal stalls. It is the common pattern, not our data.
- Not done: no second person has attacked these runs yet. Until that happens they are a first draft.

## Sources

- `docs/bin/research-2026-12/B-market-malaysia.md` (registrations, portal access, grants)
- `docs/bin/research-2026-12/C-compliance-legal-finance.md` (bank vendor terms, unverified items)
- `docs/bin/research-2026-12/E-platform-catalogue.md` (vault limits, product maturity)
- `Software Blueprint/Exposure/PRD-003-outbound-pipeline.md`
- `docs/decisions/DR-0003-services-line-handbook-and-rendered-site.md`
