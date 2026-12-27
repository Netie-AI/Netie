---
status: proposed
date: 2026-12-27
decision-makers: founder
---

# DR-0006 - Who each product is for, and which one is sold first

## Context and Problem Statement

On 2026-12-27 the founder brought a three-layer map: founder control, business, consumers, on one
shared core. He asked whether it is right and whether the company under it is ready. Three
reviewers checked it separately: one against the code, one as a buyer and investor, one against
the company's own rules. They were agents of one model, so their agreement is weaker evidence than
three people would be.

The idea is sound: one job per app, three kinds of reader, one engine and one key vault. The map
as written has six faults.

1. Netie Control is drawn as a product and an orchestrator. DR-0001 makes it Crew's board view.
2. Cortex is drawn as "memory and ontology". It is the governed engine: evidence, ledger, approval,
   refusal. DMS, Crew and the personal tools each keep their own stores today.
3. The butler, Tracker and Planner are drawn as consumer products. They are single-owner tools on
   the founder's own server. The butler's own law keeps bank data out of every Netie service.
4. AirGPT is drawn as a separate consumer product. The ruling of 2026-12-25 makes it the face
   of the same app, with Crew inside it and Cortex as the brain.
5. "Self-improving" and "high-accuracy" are claims with no proof a customer could check.
6. It does not say what a customer buys first. It also leaves out Deck Engine and Meetings, which
   are in the bundle.

## Considered Options

1. Adopt the map as written. Rejected for the six faults above.
2. Keep the constitution as it is and drop the map. Rejected: `NETIE.md` never said who each app is
   for, so agents kept guessing.
3. Keep the map's idea and correct it. Chosen.

## Decision Outcome

| Group | What is in it | Rule |
|---|---|---|
| Sold to companies | One bundle: DMS / Spaces, Crew, Deck Engine, Meetings. Custom engineering agents are the second door | The only group we sell, demo to buyers or spend sales time on now |
| Personal edition, later | AirGPT, as the personal edition of the same app | Waitlist only until the gate below |
| Founder's own tools | Owner Console, home page, butler, Tracker, Planner | Never sold as they stand, never shown as products |
| Underneath, never sold alone here | Cortex (governed engine) and OpenVault (keys, routing, leave-machine gate) | One of each, for every group |

Pointer, Space, DropConvert, Constructor and FreeIDE stay as `NETIE.md` defines them. They are parts
or previews, not extra product lines to pitch.

**First sale.** A fixed-fee, read-only look at one department's weekly work, which leads into
building that one job. The drawing reader opens conversations on the engineering side. It is a
demo for review, not a product.

**Gates.** A new product line needs the gate before it.

| Gate | Passed when |
|---|---|
| G0 | The company can sign, invoice, and show in writing that it owns what it sells |
| G1 | One company pays for the first look |
| G2 | One build is accepted against test questions agreed beforehand |
| G3 | That customer pays monthly for three months |
| G4 | Three paying companies, and one install done without rewriting the product |

The personal edition opens after G4. The thresholds are a judgement, not a measurement.

**How the products improve.** Agents and people propose a change, checks run, a named person
approves, then it ships. Say that. Do not say "self-improving".

**Data walls.** Founder's private data, employers' data and each customer's data are separate zones.

1. Nothing crosses from one zone to another, and none of it trains a model.
2. Each customer has their own database, keys, memory and logs.
3. The founder's view of a customer shows health and usage counts, not content, unless the customer
   gives a named, time-limited, logged grant.
4. A test must prove that one zone cannot read another before the first customer goes live.

## Consequences

- Good: an agent can tell in one table which group a request belongs to.
- Good: the consumer side stops taking time while there is no paying customer.
- Bad: work already done on personal apps waits, or stays personal.
- Open: whether the personal and business editions ship as one install (Cortex drafts 600 and 601).
- Open: the wall test in rule 4 does not exist yet.

## Confirmation

`scripts/test_product_map.py` fails if `NETIE.md`, `README.md` or the service catalogue lose the
group table or put a founder's own tool in the sold group. Nothing checks the website against it.
