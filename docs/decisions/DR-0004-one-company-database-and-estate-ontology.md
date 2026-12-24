---
status: accepted
date: 2026-12-10
decision-makers: founder
---

# DR-0004 - One company database, and the schema is the ontology

## Context and Problem Statement

On 2026-12-10 the founder asked for the internal tools a large company has (a knowledge
library, a wiki, a support question-and-answer tool) on one centralised backend: one
collection point for everything, every item well labelled and classified by AI on arrival,
every Netie backend connected to the same database, and one central ontology for the
whole estate. He called the collection point the knowledge repository.

Read in the repos the same day, not assumed:

1. DMS already has most of a store. Its Postgres control plane holds `document_chunks`
   (`alembic/versions/0003_document_chunks.py`) and a Library with chunk search
   (`routes/library.py`). It has two ontology stores (`0004_ontology_store.py`, read by
   `space_ontology.py`, and `0007`/`0008`, read by `routes/ontology.py`). Source
   connections, the estate catalog, knowledge notes and the MCP route exist in code and are
   off by default (`DMS_CONNECT_API`, `DMS_ESTATE_CATALOG`, `DMS_SPACE_KNOWLEDGE`,
   `DMS_MCP`).
2. The estate already has an ontology law. `scripts/dms_ontology.py` in this repo says
   "Ontology objects = tables this Space may read. Nothing invented." DMS derives a Space's
   ontology from its source: one object per table with a primary key, one link per declared
   foreign key, no guessed joins (`dms_executor/space_ontology.py`).
3. Nothing in the repos read gives a document a label, and nothing names the entity types
   the company itself runs on (organisation, person, deal, project, meeting, task).
4. `DOCUMENT_SYSTEM.md` skips a wiki of any kind. `CLAUDE.md` refuses new product names.

So the gap is a schema and two rules, not a product.

The PRD Agent routed the ask the same day (`Internal/Agents/AGENT_SYSTEM.md` section 5).
Its verdict is NEEDS-YOU: four founder decisions, listed below. It also found the PRD
ledgers in git behind the product repos (DMS PRD-001 ends at F110 while dms main cites
later rows), so the new rows carry placeholder ids for the founder to assign.

## Considered Options

1. A knowledge-management product: adopt or build a wiki or library tool with its own
   database.
2. A graph or document store with a free-form ontology, filled by a model that extracts
   entities and relations from text.
3. One relational company database whose schema is the ontology. DMS stores and serves it.
   A model may propose labels under fixed rules. Every backend files through one contract.

## Decision Outcome

Option 3.

Option 1 is a second store and a second place where truth lives. Option 2 lets a model
invent objects and links, which is the one thing the existing ontology law forbids, and it
cannot be verified: a guessed relation has no key to check.

Rules:

1. **One store, isolated.** The company database is one Postgres database running as its
   own instance (`deploy/estate/`): its own container, volume and network, bound to
   loopback, with nothing else in it. DMS connects to it as a source, and DMS is the only
   place people and agents ask it questions. No product gets its own copy.
2. **The schema is the ontology.** An object type is a table with a primary key. A link is
   a declared foreign key. `scripts/estate_schema.sql` is the source.
   `ecosystem/ESTATE-ONTOLOGY.md` is generated from it and is never edited.
3. **One way in.** Every backend, agent or person that files something is registered as a
   source system and files through one deposit interface that follows the ingest contract
   (`ingest_document`). A file is stored once per collection by content hash. Every arrival
   is recorded, including the refused ones. No backend connects to the database itself:
   that would skip the safe path in `NETIE.md` section 4. The deposit interface is DMS
   work and needs founder decision 3 below.
4. **Collections never mix.** Every row belongs to one collection. Links carry the
   collection in a composite foreign key, so a cross-collection link cannot be written.
   On PostgreSQL, row security shows a session one collection, and nothing when no
   collection is set. A collection separates data. It does not grant a right to hold it:
   files that belong to an employer or to a customer without a contract do not enter the
   company database at all.
5. **A model proposes labels. It does not invent them.** Facets are fixed in the schema
   (`doc_type`, `domain`, `process`, `industry`, `sensitivity`, `lifecycle`). Label names
   are data that a person adds. A proposal at or above 0.90 confidence is applied by rule
   and the rule is recorded as the decider (this is founder decision 2: set the line to
   1.0 and every label waits for a steward). Below that it waits for a person. A label
   outside the taxonomy is rejected. No type means unclassified, not a guess. Sensitivity
   starts at the collection floor and only goes up.
6. **Three internal tools are three views, not three products.** The library is the DMS
   Library over this database. The wiki is the rendered handbook (DR-0003). The support
   tool is a DMS question over the same Space, which abstains when the evidence is missing.
7. **This DR builds the contract only.** No DMS code changes here. What DMS needs in order
   to host this goes through the PRD-001 feedback ledger. The routing verdict for the five
   parts of the ask is in `docs/company/KNOWLEDGE-BASE.md`.

### Founder decisions this DR needs (from the PRD Agent verdict)

1. **Is Netie itself one DMS install?** Yes means the company database is a source of one
   Space and text documents go in through the existing upload (EPIC-015). No new code.
2. **Are document labels in PRD-001, and may a label apply without a steward?** The
   smallest slice: a model proposes from a steward-owned list at ingest and a steward
   confirms, as the estate catalog already does for tables.
3. **Pull EPIC-014 forward for internal use, and add a deposit tool?** EPIC-014 (read
   tools over MCP) is deferred until a buyer asks. A deposit or search tool has no epic.
4. **Accept an estate vocabulary at all?** Accepting this DR is that yes. "DMS is the only
   store" also moves a product boundary, so it needs one sentence in `NETIE.md`, written
   by the founder.

Founder reply, 2026-12-11: "Idk u scale and create isolated kb then and improve whole
strcutrue of netie kb netie wiki". Read as an answer to decision 1: the knowledge base is
its own isolated instance, not something inside a DMS install, and it should be loaded
and measured at scale. Decisions 2 to 4 were not answered. The defaults written in this
DR stand until the founder changes them, and the DR stays proposed.

Already settled, no decision needed: a wiki is declined (`DOCUMENT_SYSTEM.md`, DR-0003).
Direct database access by backends is declined (`NETIE.md` section 4).

### Consequences

- Good: the ontology can be verified. Every object has a key and every link is a
  constraint the database enforces.
- Good: nothing new to run. One database, the DMS that exists, the DropConvert that exists.
- Bad: a relational schema is less flexible than a graph. A new kind of thing needs a
  table and a migration. That friction is intended.
- Bad: the 0.90 line and the six facets are first guesses. Neither is measured on real
  documents. Measure label accuracy on at least 300 documents before trusting the line
  (R-0010).
- Bad: DMS grants access by table today. Row-level grants are an open epic in the DMS
  ledger. Until that lands, the row security in this DR is enforced by Postgres, not by DMS.
- Bad: this was built before the routing verdict came back, in this repo only. If the
  founder rejects the DR, the branch is deleted and nothing else changes.

## Confirmation

- `scripts/test_estate_ontology.py` - schema executes on SQLite; every table is an object
  with a key; every object connects to `document`; cross-collection links, unlabelled
  facets and deciderless labels are refused; ingest dedupes and records every arrival;
  label decisions follow rule 5.
- `python3 scripts/estate_ontology.py pg-check` - schema, row security and assertions
  executed on PostgreSQL in the `estate-ontology` workflow. It fails without a server. It
  does not skip.

## What is measured and what is assumed

Measured on 2026-12-10 and 2026-12-11: 24 SQLite tests pass. On PostgreSQL 16.15 the
contract check and the deploy check pass: schema, row security, the application role, the
seed loaded twice, then assertions as the application role. 25 guards were removed one at
a time across the gates (14, then 11 after the deploy and seed work) and all 25 were
caught. The derived ontology has 20 objects and 37 links.

The seed files this repo's own 64 governed documents into the public collection: 286
labels applied by path rules, none waiting, none unclassified, 21 product links.

Scale, on one sandbox PostgreSQL 16.15 with default settings (a measurement, not a gate;
`scripts/estate_bench.pg.sql`): 1,000,000 documents in 20 collections, 3,000,000 labels and
1,000,000 project links, 961 MB on disk.

| Operation, as the application role with row security on | Time |
|---|---|
| Load 1,000,000 documents (owner) | 17 s |
| Is this file already here (hash lookup) | 0.05 ms |
| File one document | 0.6 ms |
| Count documents of one type in my collection (7,143 match) | 14 to 50 ms |
| Fifty documents of one project (5,000 candidates) | 72 ms |
| Rows of another collection visible | 0 |

The label count took 179 ms on the same data under the first design, where a label row
had no collection of its own and row security had to look up its document. Carrying
`collection_id` on `document_label` removed that lookup. That is why the column is there.

Assumed: that these entity types are the right first set. They come from the handbook
pages in `docs/company/`, not from running the company. Assumed: that DMS can connect to
this database as a Postgres source and derive the same objects and links. That was read in
the DMS code and was not run.

Not measured: the container. No Docker daemon was available, so `docker compose up` has
not been run. `docker compose config` accepts the file, and the SQL it mounts is what the
deploy check executes.

Not done: no database is deployed on the NAS. No backend is connected. No model has been
called. Only the repo's own public documents have been classified, by path rules.

## Amendment, 2026-12-24: accepted, and how the four stores divide the work

The founder delegated the open decisions on 2026-12-24 ("build all, check all, decide
best, scale, merge, improve"). Decided on the defaults this record proposed:

1. Isolated install: answered by the founder on 2026-12-11. Running on the NAS since then.
2. The 0.90 auto-apply line stays. Below it a label waits for a person.
3. The next DMS step is EPIC-014 plus a deposit tool. No DMS code is touched by this record.
4. `NETIE.md` gets its one-sentence change only through its own pull request, not here.

Four stores, one role each. None is a second copy of another:

| Store | Role | Where |
|---|---|---|
| This repo and the rendered handbook | Governed docs, reviewed by pull request | GitHub, `wiki.netie.ai` once Pages is on |
| BookStack `netie-wiki` | Internal working wiki, drafts and notes | NAS, Tailscale only |
| Paperless `netie-library` | The one intake for files: originals and OCR | NAS, Tailscale only |
| Estate DB `netie-estate-db` | The structured record: objects, links, labels | NAS, `127.0.0.1:5433` |

Paperless feeds the Estate DB through `scripts/estate_paperless.py`, which uses the same
`ingest_document` and `decide_labels` contracts as every other backend. Only a person's
tag (`facet:name`) becomes a label; nothing is guessed. Measured: 2 tests against a fake
Paperless API (paging, duplicate bytes, empty file, tag outside the taxonomy, sensitivity
raise, double load). Not measured: a run against the live library, which held 0 files on
2026-12-24.
