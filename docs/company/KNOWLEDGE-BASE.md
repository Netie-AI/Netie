# Knowledge base

Owner: solution lead
Status: draft

Where company knowledge lives, how a file gets in, how it is labelled, and how every
backend connects. This is the central repository the founder asked for. It is a tested
contract, an isolated install that has not been run on the NAS yet, and a seed that files
this repo's own documents. No backend is connected yet. It
exists because of `docs/decisions/DR-0004-one-company-database-and-estate-ontology.md`,
which is still proposed.

## The idea in five lines

1. One database holds the company's records. DMS stores it and answers questions over it.
2. The ontology is the schema: a table with a key is an object, a foreign key is a link.
3. There is one way in. Every file is hashed, stored once per collection, and recorded.
4. A model proposes labels from a fixed list. It cannot invent one. Weak ones wait for a person.
5. Collections never mix. A customer's files and Netie's own files cannot be linked.

## The isolated install

`deploy/estate/` is one PostgreSQL container with its own volume and network, bound to
loopback, holding this database and nothing else. Applications log in as `netie_app`. That
role sees one collection at a time, sees nothing when no collection is set, cannot delete,
cannot rewrite the arrival log and cannot add labels or collections. The owner account is
for seeding and migrations only. Steps are in `deploy/estate/README.md`.

The seed (`scripts/estate_seed.py`) loads the label taxonomy, the products and this repo's
own governed documents into the collection `netie-public`. The collection `netie`
(internal) starts empty.

## Three internal tools, three views, no new product

| The tool a large company has | Our view | Exists today |
|---|---|---|
| Knowledge library | DMS Library over the company Space | Library and chunk search exist in DMS |
| Wiki | The rendered handbook at `wiki.netie.ai` (DR-0003) | Built, not deployed |
| Support question and answer | A DMS question over the same Space. It cites, and it abstains when the evidence is missing | Chat over a documents Space exists in DMS |

A wiki product and new named tools are declined by existing law (`DOCUMENT_SYSTEM.md`
section 1, `CLAUDE.md`). Nothing from any other company's internal tools enters a repo.

## How a file travels

```
any backend -> deposit interface -> hash -> stored once per collection -> ingest_event
                                               |
                                               v
                           model proposes labels -> rule decides -> applied | waits | rejected
                                               |
                                               v
                      DMS Space over the database -> library, questions, handbook links
```

The deposit interface is not built. Until it is, text documents go in through the
existing DMS upload.

## Objects and links

`ecosystem/ESTATE-ONTOLOGY.md` is the full list, generated from
`scripts/estate_schema.sql`. In short: 20 objects and 37 links.

| Group | Objects |
|---|---|
| Who | `organisation`, `person` |
| What we sell and build | `product`, `project`, `deal`, `tender` |
| What happens | `meeting`, `task` |
| What we hold | `document`, `ingest_event` |
| How it is labelled | `label`, `document_label` |
| Boundaries | `collection`, `source_system` |
| Links | `document_organisation`, `document_person`, `document_project`, `document_product`, `document_meeting`, `meeting_person` |

A new kind of thing needs a table and a migration. That friction is intended: a thing
nobody will give a key to is not an object yet.

## Labels

Facets are fixed in the schema. Names are data that a person adds.

| Facet | Answers | Starter names (loaded by the seed; a person may add more) | One per document |
|---|---|---|---|
| `doc_type` | What is it? | contract, proposal, statement-of-work, meeting-minutes, invoice, runbook, policy, research-note | yes |
| `domain` | Which part of the company? | sales, delivery, finance, legal, security, product, people | no |
| `process` | Which process in `PROCESS-MAP.md`? | market-to-lead, lead-to-cash, idea-to-release, issue-to-resolution | no |
| `industry` | Which playbook in `INDUSTRY-PLAYBOOKS.md`? | electronics, banking, public-sector, data-centre, logistics | no |
| `sensitivity` | Who may see it? | public, internal, confidential, restricted | yes |
| `lifecycle` | Is it current? | draft, in-use, superseded, archived | yes |

What happens to a label a model proposes (`decide_labels` in `scripts/estate_ontology.py`):

| Case | Result |
|---|---|
| Name is not in the taxonomy | Rejected. A model cannot create a label |
| Confidence at or above 0.90 | Applied, with the rule recorded as the decider |
| Confidence below 0.90 | Waits for a person |
| Two strong candidates for a one-per-document facet | Both wait for a person |
| No type applied | The document is unclassified and goes to a person's queue. No guess |
| Sensitivity | Starts at the collection floor. A guess of 0.50 or more can raise it. Nothing lowers it |

Whether a label may apply with no steward at all is a founder decision in DR-0004.

## How each backend connects

No backend connects to the database directly. That would skip the safe path in `NETIE.md`
section 4. Each one registers as a source system and uses the deposit interface.

| Backend | Would file | Connected |
|---|---|---|
| DropConvert | Converted files of any type | no |
| Space | Documents a person saves | no |
| Meetings app | Minutes, tasks, attendees | no |
| Exposure outbound | Deals and tenders (counts and stages, no prospect emails) | no |
| Leads API | Briefing requests as organisations and deals | no |
| deck-engine | Decks and documents it produces | no |
| Cortex crew | Run reports | no |

## Collections

Every row belongs to one collection, for example the company's own records, or one
customer's engagement. Links carry the collection, so a cross-collection link cannot be
written. On PostgreSQL a session sees one collection, and nothing when none is set.

A collection separates data. It does not grant a right to hold it. Files that belong to an
employer, or to a customer with no contract, do not enter the company database at all.

## Routing verdict for the ask

The PRD Agent routed the five parts of the founder's ask. Nothing was ticketed.

| Part | Verdict |
|---|---|
| One central repository | Text documents in one DMS install: exists (EPIC-015). One database for every app and file type: PRD amendment |
| Labelled and classified by AI | No epic. PRD amendment |
| Internal tools | Library and questions exist. Wiki and new named tools: declined |
| Every backend connected | Read tools: EPIC-014, deferred. Direct database access: declined. Deposit tool: PRD amendment |
| One estate ontology | PRD amendment, decision record first. DR-0004 is that record |

The four founder decisions are listed in DR-0004.

## How to check it

```
cd scripts && python3 test_estate_ontology.py      # SQLite gate
python3 scripts/estate_ontology.py check           # generated ontology is current
python3 scripts/estate_seed.py summary             # what the seed files, by type
ESTATE_PG_DSN=postgresql://... python3 scripts/estate_ontology.py pg-check
ESTATE_PG_DSN=postgresql://... python3 scripts/estate_ontology.py pg-deploy-check
```

The two PostgreSQL checks fail when no server is given. They never skip.

## What is measured and what is assumed

- Measured: the schema, the row security and the assertions executed on PostgreSQL. The
  SQLite gate passes. Guards were removed one at a time and each removal was caught. The
  counts are in DR-0004.
- Measured in the DMS code: the Library, document chunks and the ontology derivation rule
  exist. Several DMS routes this design leans on are off by default.
- Assumed: the entity types, the six facets, the starter names and the 0.90 line. None is
  measured on real documents. Label accuracy needs at least 300 documents before any claim.
- Assumed: that DMS derives the same objects and links when this database is connected as
  a source. Read in the code, not run.
- Measured: the seed files this repo's governed documents with a type on every one, and
  loads twice without change. Scale figures at one million documents are in DR-0004.
- Not measured: the container itself. No Docker daemon was available where it was built.
- Not done: nothing deployed on the NAS, no backend connected, no model called. Only this
  repo's public documents are classified, by path rules.

## Sources

- [DR-0004](../decisions/DR-0004-one-company-database-and-estate-ontology.md)
- [DR-0003](../decisions/DR-0003-services-line-handbook-and-rendered-site.md)
- [Estate ontology](../../ecosystem/ESTATE-ONTOLOGY.md), generated
- `scripts/estate_schema.sql`, `scripts/estate_ontology.py`, `scripts/estate_seed.py`, `scripts/test_estate_ontology.py`
- `deploy/estate/README.md`
- [NETIE.md](../../NETIE.md) section 4, [Internal/Agents/AGENT_SYSTEM.md](../../Internal/Agents/AGENT_SYSTEM.md) section 5
- [PROCESS-MAP.md](PROCESS-MAP.md), [INDUSTRY-PLAYBOOKS.md](INDUSTRY-PLAYBOOKS.md)
