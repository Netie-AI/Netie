# Netie company handbook

Owner: founder
Status: draft

How the company sells, delivers, deploys, stays safe and stays legal. The product side of
Netie is documented in the eight tiers (`NETIE.md`, white papers, PRDs, TAS, decision
records). This handbook is the company side that those tiers did not cover. It exists
because of `docs/decisions/DR-0003-services-line-handbook-and-rendered-site.md`.

## Read this first

- **No customer yet.** Everything here is method written before the first engagement. It
  will be wrong in places. Correct the page after the first real deal, not before.
- **No certification is held.** Every certification in this handbook is planned.
- **Not advice.** Legal, tax and accounting points are a summary of sources, with the
  professional named where one is needed.
- **The repo is the source.** `wiki.netie.ai` is built from these files by
  `scripts/build_handbook.py`. Change the file, merge, and the site follows.

## Pages

| Question | Page | Owner hat |
|---|---|---|
| Who does what, and who decides? | [Organisation](ORGANISATION.md) | founder |
| How does work flow from first contact to cash and support? | [Process map](PROCESS-MAP.md) | founder |
| What do we sell? | [Service catalogue](SERVICE-CATALOGUE.md) | account lead |
| How does one engagement run? | [Delivery method](DELIVERY-METHOD.md) | delivery lead |
| How is each platform deployed, and what is dangerous? | [Deployment guides](DEPLOYMENT-GUIDES.md) | delivery lead |
| What must be true before go-live and on a customer site? | [Safety and security](SAFETY-AND-SECURITY.md) | security owner |
| Which rules bind us, and which certifications are planned? | [Compliance roadmap](COMPLIANCE-ROADMAP.md) | security owner |
| How do quoting, invoicing, tax and the books work? | [Finance and admin](FINANCE-AND-ADMIN.md) | finance and admin |
| Which contracts do we need, and what must they say? | [Legal pack](LEGAL-PACK.md) | founder |
| Who do we sell to, and how do we qualify and answer objections? | [Sales playbook](SALES-PLAYBOOK.md) | account lead |
| How do we get known without faking it? | [Marketing plan](MARKETING-PLAN.md) | account lead |
| How do the email, LinkedIn, tender and investor pipelines run? | [Outbound pipelines](OUTBOUND-PIPELINES.md) | account lead |
| How do we approach each industry? | [Industry playbooks](INDUSTRY-PLAYBOOKS.md) | solution lead |
| Where does company knowledge live, and how is it labelled and connected? | [Knowledge base](KNOWLEDGE-BASE.md) | solution lead |
| Where would we fail today? | [Simulations](SIMULATIONS.md) | founder |
| What does this term mean? | [Glossary](GLOSSARY.md) | solution lead |

## How the pieces fit

```
market to lead        lead to cash                 deliver                      issue to resolution
(MARKETING-PLAN,  ->  (SALES-PLAYBOOK,         ->  (DELIVERY-METHOD,        ->  (DELIVERY-METHOD,
 OUTBOUND-PIPELINES)   LEGAL-PACK,                  DEPLOYMENT-GUIDES,           SAFETY-AND-SECURITY)
                       FINANCE-AND-ADMIN)           SAFETY-AND-SECURITY)

 ORGANISATION and PROCESS-MAP sit above all four. COMPLIANCE-ROADMAP constrains all four.
```

## Rules for editing this handbook

1. One page per question. If a new page does not answer a question in the table, it does
   not get created.
2. First lines of every page: title, `Owner:`, `Status:` (`draft` or `in use`).
3. No dates in filenames. In the body, a dated fact appears only as a snapshot's record,
   naming the snapshot in `docs/bin/research-2026-12/`. When a snapshot is stale, take a new
   one. Do not edit the old one.
4. Every page ends with what is measured and what is assumed.
5. A simulated deal says SIMULATION in its heading. A certification is "planned" until the
   certificate exists. No customer, employer or revenue is named as proof.
6. `python3 scripts/build_handbook.py validate` must pass. It is part of `make ci`.

## What is measured and what is assumed

- Measured: the gate in rule 6 runs in `scripts/test_handbook.py` and is shown able to fail on each rule.
- Measured: the research snapshots record which pages were opened and which facts could not be confirmed.
- Assumed: that this set of sixteen pages is the right minimum. It came from a public
  document inventory in snapshot A, not from running the company.
- Not done: no page has been reviewed by a lawyer, an accountant or a customer.

## Sources

- `docs/decisions/DR-0003-services-line-handbook-and-rendered-site.md`
- `Internal/Rules/DOCUMENT_SYSTEM.md`
- `docs/bin/research-2026-12/A-company-structure.md`
