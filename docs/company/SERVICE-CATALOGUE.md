# Service catalogue

Owner: account lead
Status: draft

This page summarises Netie's five services and how they are bought. The source of truth for the wording is `lib/services.ts` in the landing repo (`Netie-AI/landing`, folder `netie-agent`). This page is a hand summary and can drift: if the two disagree, the landing file wins (DR-0003). Netie is pre-revenue, so no service here has been sold yet.

## Who the offer is for

Operations, finance and delivery leaders at companies of 500 people or more in Singapore, Malaysia and Indonesia (the `HERO.fit` line).

## The product portfolio

From DR-0006 (proposed). Services below are how a customer buys; this is what they end up using.

| Group | What is in it | Sold? |
|---|---|---|
| Sold to companies | One bundle: DMS / Spaces, Crew, Deck Engine, Meetings. Second door: custom engineering agents | Yes, this is what we sell |
| Personal edition | AirGPT, the personal edition of the same app | Later. Waitlist only |
| Founder's own tools | Owner Console, home page, butler, Tracker, Planner | No |
| Underneath | Cortex (engine) and OpenVault (keys and gate), one of each for every group | Not on its own |

What to offer first: a fixed-fee, read-only look at one department's weekly work, which leads into
building that one job. State today: DMS is live, Crew is in preview, the drawing reader is a demo for
review only. Nobody has paid for any of it yet.

## The five services

The five entries in `PRACTICES`, in file order.

### 1. Find the work to hand over (consulting)

- Pain: everyone wants AI, but nobody knows which work to start with.
- Customer receives: work map by department, team and role; ranked list with a business case per task; data access and security plan.
- Customer does: gives one hour with each team lead.
- Netie does: interviews, writes down every role's repeat work, costs each task.
- Safety: read-only. The customer's sponsor signs off the list before anything is built.
- Length: 2 to 3 weeks.

### 2. Build and launch AI assistants (software)

- Pain: people spend hours on minutes, reports and chasing updates.
- Customer receives: assistants for each role in scope; answers that show their source; automatic checks before every update.
- Customer does: sends real examples of the work, like last week's minutes.
- Netie does: builds, connects, tests against those examples and launches team by team.
- Safety: anything that leaves the system waits for a named person's approval. Every change can be undone.
- Length: 8 to 12 weeks.

### 3. AI servers in your building (hardware and servers)

- Pain: the data cannot leave the building, so cloud AI is off the table.
- Customer receives: site survey and shopping list; servers installed and tested; runbooks the customer's team can follow.
- Customer does: shows the server room and who looks after it.
- Netie does: surveys the site, sizes and installs the servers, trains the customer's team.
- Safety: the customer's infrastructure lead signs off each test before handover. Hardware stays the customer's asset.
- Length: 4 to 16 weeks, set by hardware delivery.

### 4. Move and speed up your AI models (performance)

- Pain: the AI runs slowly or costs too much, or the chip supplier must change.
- Customer receives: the model on the new hardware; before-and-after quality and speed report; 12-month capacity plan.
- Customer does: shares the model and a set of test questions.
- Netie does: moves it, tunes it, proves with before-and-after tests that quality held.
- Safety: the old setup stays live until the customer accepts the test report. Switching back takes minutes.
- Length: 3 to 6 weeks.

### 5. Run it and train your people (managed service)

- Pain: tools get built, then nobody looks after them and use drops off.
- Customer receives: monthly report against the starting numbers; new tasks every month; training and office hours.
- Customer does: names one owner.
- Netie does: monitors, fixes, adds new tasks monthly, runs short training sessions.
- Safety: new tasks go live only after passing the checks and the owner's approval.
- Length: monthly, with a 6-month minimum.

## Commercial terms

From the landing services page (`app/services/page.tsx`), `STEPS` and `FAQ_SERVICES`:

- Each phase is a fixed fee on one purchase order, quoted in writing after the briefing.
- Hardware is quoted at cost plus a stated handling fee, or the customer buys it direct from the vendor Netie specifies.
- Sequence: Assess (weeks 1 to 2, fixed fee), Build (weeks 3 to 12, fixed fee, one purchase order), Prove (days 30, 60 and 90, included), Grow (monthly, retainer).
- The build is paid at milestones the customer signs: order, first assistant live, acceptance.
- Part of the fee can depend on an agreed result when the assessment gives clear starting numbers.
- The customer owns the code, steps, checks and runbooks. Netie's open-source tools stay open source.

No service price is published, and this page states none. Not legal advice: a commercial lawyer should review the contract behind a quote.

## The rates page

`app/rates/` in the landing repo is not a service price sheet. It lists product subscription tiers in USD: individual Basic, Pro and Ultra; team display, Ultra and Giga; and a per-seat line. It says the usage base rate is not published and checkout is not wired: waitlist or contact only. The old MYR catalogue for small jobs at `/hire/` was removed on 2026-12-26 and must not be quoted. The amounts are in `lib/rates.ts`. They are not copied here: prices change, and they are not service fees.

## Delivery phase and product per service

Phases are those in DELIVERY-METHOD.md.

| Service | Delivery phase | Netie product it may use |
|---|---|---|
| 1. Find the work to hand over | Assess | None needed |
| 2. Build and launch AI assistants | Build, deploy, hypercare | Cortex, OpenVault, DMS |
| 3. AI servers in your building | Assess (site survey), deploy | None. OpenVault may sit in front of a hosted model runtime |
| 4. Move and speed up your AI models | Assess (baseline tests), build, deploy | None |
| 5. Run it and train your people | Operate | Whatever was deployed |

The landing sequence maps onto them: Build is build and deploy, Prove is hypercare, Grow is operate.

Maturity caveat, for every product in the table:

- `STATUS.md` says "Nothing is sellable yet." The products are used inside a service, with no product licence fee today. Cortex and OpenVault are Apache-2.0. DMS and this repo are public but carry no licence, and Crew and Deck Engine are private (checked 2026-12-27).
- Hardware and model serving are not Netie products (`NETIE.md` section 2). Services 3 and 4 work on other vendors' equipment and software.
- Snapshot E records that the DMS host install is not yet proven on a clean machine, that Cortex says "Process-level isolation is not shipped", and that OpenVault must not bind to a public or LAN interface.
- The landing file labels DMS "Live" and the rest "Preview". `STATUS.md` is the authority on what is sellable.
- Where a service uses a Netie product, the safe path in `NETIE.md` section 4 applies (DR-0003 rule 1).

## What is measured and what is assumed

- Measured: the wording was read from the landing files. No script keeps the two in step.
- Not measured: each length is a landing-site statement, not a delivery record.
- Assumed: the delivery phase and product columns are this page's judgement, from `NETIE.md` and snapshot E.
- Not stated in any file read: service fees, the hardware handling fee, the share of a fee that can depend on results.
- Drift in the source: `lib/services.ts` holds a second list, `OFFERS`. There the assessment is "2 weeks", hardware is "at cost" with no handling fee, and a "Company Map and Insights" offer is added. The founder should pick one. Until then, quote `PRACTICES`.

## Sources

- `lib/services.ts`, `lib/rates.ts`, `app/services/page.tsx`, `app/rates/page.tsx` in the landing repo
- [NETIE.md](../../NETIE.md), sections 2 and 4, and [STATUS.md](../../STATUS.md)
- [docs/decisions/DR-0003-services-line-handbook-and-rendered-site.md](../decisions/DR-0003-services-line-handbook-and-rendered-site.md)
- docs/bin/research-2026-12/E-platform-catalogue.md (snapshot E)
