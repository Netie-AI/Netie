---
status: accepted
date: 2026-12-10
decision-makers: founder
---

# DR-0003 - Services line, company handbook as reference docs, and a rendered site

## Context and Problem Statement

On 2026-12-10 the founder asked for three things at once: a sales engine, a marketing
approach for a Netie consultancy line, and "a whole company structure" with deployment
guides, safety measures, certifications and a glossary, published at `wiki.netie.ai`.

Three facts in the estate constrain how that can be done. All three were read, not assumed.

1. `STATUS.md` says "Nothing is sellable yet." The products are stage 1 forks and previews.
   The only thing a buyer can purchase this quarter is people doing work: the services
   already described on `netie.ai/services/` (repo `Netie-AI/landing`, `lib/services.ts`).
2. `Internal/Rules/DOCUMENT_SYSTEM.md` section 1 skips "a wiki of any kind", because a wiki
   runs parallel to the repo and rots. The eight tiers have no slot for a hand-edited wiki.
3. `CLAUDE.md` refuses new product names that are not in `NETIE.md` and names OpenWiki as
   an example. `exposure/` already exists as the marketing pack (PRD-002).

So the request cannot be met by standing up a wiki product or a second sales tool. It can
be met inside the existing law.

## Considered Options

1. Stand up a wiki (Wiki.js, Outline, BookStack, GitHub Wiki) at `wiki.netie.ai` and write
   the company there.
2. Do nothing new: keep the eight tiers and tell the founder the repo is the wiki.
3. Keep the repo as the only source. Add the missing company knowledge as reference docs
   under `docs/company/`. Render the whole estate to a static site with a script, and serve
   that at `wiki.netie.ai`. Extend `exposure/` for outbound sales instead of a new product.

## Decision Outcome

Option 3.

Option 1 breaks the document law on day one and creates a second place where truth lives.
Option 2 ignores a real gap: the estate documents products and agents well, and says almost
nothing about how the company sells, delivers, invoices, stays legal or deploys at a
customer site.

Rules:

1. **Services are the first revenue line, and they are not a product.** Field assessment,
   assistant builds, private AI servers, model migration and managed operation are sold as
   fixed-fee phases. They do not get a plane, a repo or a TAS. Where delivery uses a Netie
   product, the safe path in `NETIE.md` still applies. This DR proposes one sentence for
   `NETIE.md` section 1 or 3 saying so. The founder writes it. This DR does not edit
   `NETIE.md`.
2. **The handbook is reference tier.** Company knowledge lives in `docs/company/` as stable
   explainers: organisation, process map, service catalogue, delivery method, deployment
   guides, safety, compliance roadmap, finance and admin, legal pack, sales playbook,
   marketing plan, outbound pipelines, industry playbooks, simulations, glossary. No dates
   in filenames. Each page states its owner hat and its status.
3. **Dated research is archive tier.** Web research behind the handbook is a snapshot. It
   lives in `docs/bin/research-2026-12/` and is cited by the handbook, never read as current
   truth. Laws, thresholds and grant windows change. A page that depends on one says which
   snapshot it came from.
4. **`wiki.netie.ai` is a rendering, not a wiki.** `scripts/build_handbook.py` assembles the
   governed documents and builds a static site. Nobody edits the site. Every page links to
   its source file. The build is a script, so regeneration heals drift (R-0009, R-0013).
5. **Honesty rules for the handbook.** A certification is listed as planned until a
   certificate exists. A simulated deal is labelled SIMULATION in its heading. No customer,
   employer or revenue is named as proof. `scripts/test_handbook.py` reuses the Exposure
   claims denylist on every handbook page.
6. **Outbound sales extends Exposure.** PRD-003 adds prospects, drafted touches, a named
   human approval and a capped send to `exposure/`. Sending is off by default. No scraping,
   no bought lists, no LinkedIn automation.
7. **Private data never enters this repo.** Prospect records, price floors, bank details and
   signed contracts stay on the NAS. This repo is public.

### Consequences

- Good: one source of truth. The site cannot disagree with the repo for longer than one
  build.
- Good: nothing here needs a new repo, a new product name or a paid tool.
- Bad: the handbook is written before the first customer. Most of it is method, not
  experience. It is marked draft and must be corrected after the first real engagement.
- Bad: `lib/services.ts` in the landing repo stays the source for service wording, and
  `docs/company/SERVICE-CATALOGUE.md` summarises it by hand. That is a known drift risk
  until a generator reads one from the other.
- Bad: the WIP law is two epics (DR-0001 item 9). This work is a third front. It should
  displace one, not be added.

## Confirmation

- `scripts/test_handbook.py` - every page in the site nav exists, every `docs/company/`
  page carries an owner and a status, no handbook page makes a denied claim, simulations
  are labelled, and the validator is shown able to fail on a bad page.
- `exposure/tests/test_outbound.py` - the outbound rules in item 6, each mutation-checked
  on 2026-12-10 (12 guards removed one at a time, 12 test failures).

## What is measured and what is assumed

Measured on 2026-12-10: `make ci` fails only in `scripts/test_sibling_patches.py` (9 of 10),
the same pre-existing failure `STATUS.md` records. `wiki.netie.ai` does not resolve.
`netie.ai/services/` is live and states "Each phase is a fixed fee on one purchase order".

Assumed: that a buyer will pay for services before any product is sellable. No customer has
said so. PRD-003's success assertion is how that gets tested.

## Amendment, 2026-12-24: accepted

Accepted under the founder's delegation of 2026-12-24. Two changes since the proposal:

1. Positioning follows `areas/netie-selling` as written in `MARKETING-PLAN.md` section 1:
   Netie connects the systems a company already has, lets staff ask and act across them,
   and replaces the Excel files people keep by hand. Outbound templates were rewritten to
   match (`exposure/src/netie_exposure/data/sequences.json`).
2. Names that must never appear in public material are kept as sha256 hashes in
   `claims_deny_hashed.json` and matched per word by the claims gate and the handbook
   build. The plain words are not in the repo. Proved able to fail: removing the check
   fails one exposure test and one handbook test.

`wiki.netie.ai` stays off until Pages and the DNS record are set by the repo admin.
