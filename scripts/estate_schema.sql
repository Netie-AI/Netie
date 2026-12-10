-- Netie company database: the one collection point for company knowledge.
--
-- The ontology IS this schema. An object type is a table with a primary key. A link is a
-- declared foreign key. Nothing else is an object and nothing else is a link
-- (same rule as scripts/dms_ontology.py and DMS space_ontology: no invented objects, no
-- guessed joins). scripts/estate_ontology.py derives the ontology from this file.
--
-- Portable subset: this file runs unchanged on SQLite (the stdlib gate) and on
-- PostgreSQL (the CI job and production). No vendor types, no vendor functions.
--
-- Three rules the schema itself enforces:
--   1. Every row belongs to exactly one collection, and a link can never cross
--      collections (composite foreign keys carry collection_id).
--   2. A document is stored once per collection (content hash is unique there).
--   3. A label is applied only with a recorded decider. A model can propose. It cannot
--      invent a label, because document_label references the label table.
--
-- Private data lives in the database, never in this repository. See DR-0004.

CREATE TABLE collection (
  collection_id     TEXT PRIMARY KEY,
  name              TEXT NOT NULL UNIQUE,
  owner             TEXT NOT NULL,
  sensitivity_floor TEXT NOT NULL
    CHECK (sensitivity_floor IN ('public', 'internal', 'confidential', 'restricted'))
);

-- Every backend, agent or person that writes here is registered first.
CREATE TABLE source_system (
  source_system_id TEXT PRIMARY KEY,
  name             TEXT NOT NULL UNIQUE,
  kind             TEXT NOT NULL CHECK (kind IN ('app', 'agent', 'person', 'import'))
);

CREATE TABLE organisation (
  organisation_id TEXT PRIMARY KEY,
  collection_id   TEXT NOT NULL REFERENCES collection (collection_id),
  name            TEXT NOT NULL,
  country         TEXT,
  kind            TEXT NOT NULL
    CHECK (kind IN ('self', 'prospect', 'customer', 'partner', 'investor', 'vendor', 'agency')),
  UNIQUE (collection_id, organisation_id),
  UNIQUE (collection_id, name)
);

CREATE TABLE person (
  person_id       TEXT PRIMARY KEY,
  collection_id   TEXT NOT NULL REFERENCES collection (collection_id),
  organisation_id TEXT,
  display_name    TEXT NOT NULL,
  role            TEXT,
  UNIQUE (collection_id, person_id),
  FOREIGN KEY (collection_id, organisation_id)
    REFERENCES organisation (collection_id, organisation_id)
);

CREATE TABLE product (
  product_id    TEXT PRIMARY KEY,
  collection_id TEXT NOT NULL REFERENCES collection (collection_id),
  name          TEXT NOT NULL,
  plane         INTEGER CHECK (plane BETWEEN 0 AND 4),
  repo_url      TEXT,
  UNIQUE (collection_id, product_id),
  UNIQUE (collection_id, name)
);

CREATE TABLE project (
  project_id      TEXT PRIMARY KEY,
  collection_id   TEXT NOT NULL REFERENCES collection (collection_id),
  organisation_id TEXT,
  name            TEXT NOT NULL,
  kind            TEXT NOT NULL CHECK (kind IN ('engagement', 'internal', 'product')),
  status          TEXT NOT NULL CHECK (status IN ('planned', 'active', 'done', 'dropped')),
  UNIQUE (collection_id, project_id),
  FOREIGN KEY (collection_id, organisation_id)
    REFERENCES organisation (collection_id, organisation_id)
);

-- Stages match exposure/src/netie_exposure/outbound.py STAGES.
CREATE TABLE deal (
  deal_id         TEXT PRIMARY KEY,
  collection_id   TEXT NOT NULL REFERENCES collection (collection_id),
  organisation_id TEXT NOT NULL,
  project_id      TEXT,
  service         TEXT NOT NULL,
  stage           TEXT NOT NULL
    CHECK (stage IN ('new', 'drafted', 'contacted', 'replied', 'meeting', 'proposal',
                     'won', 'lost', 'suppressed')),
  UNIQUE (collection_id, deal_id),
  FOREIGN KEY (collection_id, organisation_id)
    REFERENCES organisation (collection_id, organisation_id),
  FOREIGN KEY (collection_id, project_id) REFERENCES project (collection_id, project_id)
);

CREATE TABLE tender (
  tender_id       TEXT PRIMARY KEY,
  collection_id   TEXT NOT NULL REFERENCES collection (collection_id),
  organisation_id TEXT NOT NULL,
  title           TEXT NOT NULL,
  url             TEXT NOT NULL,
  status          TEXT NOT NULL
    CHECK (status IN ('watch', 'bid', 'no_bid', 'submitted', 'won', 'lost')),
  UNIQUE (collection_id, tender_id),
  UNIQUE (collection_id, url),
  FOREIGN KEY (collection_id, organisation_id)
    REFERENCES organisation (collection_id, organisation_id)
);

CREATE TABLE meeting (
  meeting_id    TEXT PRIMARY KEY,
  collection_id TEXT NOT NULL REFERENCES collection (collection_id),
  project_id    TEXT,
  title         TEXT NOT NULL,
  held_on       TEXT NOT NULL,
  UNIQUE (collection_id, meeting_id),
  FOREIGN KEY (collection_id, project_id) REFERENCES project (collection_id, project_id)
);

CREATE TABLE task (
  task_id         TEXT PRIMARY KEY,
  collection_id   TEXT NOT NULL REFERENCES collection (collection_id),
  project_id      TEXT,
  meeting_id      TEXT,
  owner_person_id TEXT,
  title           TEXT NOT NULL,
  status          TEXT NOT NULL CHECK (status IN ('open', 'doing', 'blocked', 'done', 'dropped')),
  UNIQUE (collection_id, task_id),
  FOREIGN KEY (collection_id, project_id) REFERENCES project (collection_id, project_id),
  FOREIGN KEY (collection_id, meeting_id) REFERENCES meeting (collection_id, meeting_id),
  FOREIGN KEY (collection_id, owner_person_id) REFERENCES person (collection_id, person_id)
);

-- The one place a file is registered. The bytes live in a blob store under blob_key.
CREATE TABLE document (
  document_id      TEXT PRIMARY KEY,
  collection_id    TEXT NOT NULL REFERENCES collection (collection_id),
  source_system_id TEXT NOT NULL REFERENCES source_system (source_system_id),
  title            TEXT NOT NULL,
  content_sha256   TEXT NOT NULL CHECK (length(content_sha256) = 64),
  blob_key         TEXT NOT NULL,
  mime             TEXT,
  language         TEXT,
  origin_uri       TEXT,
  ingested_at      TEXT NOT NULL,
  UNIQUE (collection_id, document_id),
  UNIQUE (collection_id, content_sha256)
);

-- The label taxonomy. Facets are fixed here. Names are data, added by a person.
CREATE TABLE label (
  label_id        TEXT PRIMARY KEY,
  facet           TEXT NOT NULL
    CHECK (facet IN ('doc_type', 'domain', 'process', 'industry', 'sensitivity', 'lifecycle')),
  name            TEXT NOT NULL,
  parent_label_id TEXT REFERENCES label (label_id),
  description     TEXT NOT NULL,
  UNIQUE (facet, name)
);

-- collection_id is carried here so that row security and the by-label index need no join.
CREATE TABLE document_label (
  collection_id TEXT NOT NULL,
  document_id TEXT NOT NULL,
  label_id    TEXT NOT NULL REFERENCES label (label_id),
  confidence  REAL NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
  proposed_by TEXT NOT NULL,
  status      TEXT NOT NULL CHECK (status IN ('proposed', 'applied', 'rejected')),
  decided_by  TEXT,
  decided_at  TEXT,
  PRIMARY KEY (document_id, label_id),
  FOREIGN KEY (collection_id, document_id) REFERENCES document (collection_id, document_id),
  CHECK (status = 'proposed' OR (decided_by IS NOT NULL AND decided_at IS NOT NULL))
);

-- Links from a document to what it is about. One table per pair, so every link is a
-- real foreign key that can be verified. No polymorphic "entity_id".
CREATE TABLE document_organisation (
  collection_id   TEXT NOT NULL,
  document_id     TEXT NOT NULL,
  organisation_id TEXT NOT NULL,
  PRIMARY KEY (document_id, organisation_id),
  FOREIGN KEY (collection_id, document_id) REFERENCES document (collection_id, document_id),
  FOREIGN KEY (collection_id, organisation_id)
    REFERENCES organisation (collection_id, organisation_id)
);

CREATE TABLE document_person (
  collection_id TEXT NOT NULL,
  document_id   TEXT NOT NULL,
  person_id     TEXT NOT NULL,
  PRIMARY KEY (document_id, person_id),
  FOREIGN KEY (collection_id, document_id) REFERENCES document (collection_id, document_id),
  FOREIGN KEY (collection_id, person_id) REFERENCES person (collection_id, person_id)
);

CREATE TABLE document_project (
  collection_id TEXT NOT NULL,
  document_id   TEXT NOT NULL,
  project_id    TEXT NOT NULL,
  PRIMARY KEY (document_id, project_id),
  FOREIGN KEY (collection_id, document_id) REFERENCES document (collection_id, document_id),
  FOREIGN KEY (collection_id, project_id) REFERENCES project (collection_id, project_id)
);

CREATE TABLE document_product (
  collection_id TEXT NOT NULL,
  document_id   TEXT NOT NULL,
  product_id    TEXT NOT NULL,
  PRIMARY KEY (document_id, product_id),
  FOREIGN KEY (collection_id, document_id) REFERENCES document (collection_id, document_id),
  FOREIGN KEY (collection_id, product_id) REFERENCES product (collection_id, product_id)
);

CREATE TABLE document_meeting (
  collection_id TEXT NOT NULL,
  document_id   TEXT NOT NULL,
  meeting_id    TEXT NOT NULL,
  PRIMARY KEY (document_id, meeting_id),
  FOREIGN KEY (collection_id, document_id) REFERENCES document (collection_id, document_id),
  FOREIGN KEY (collection_id, meeting_id) REFERENCES meeting (collection_id, meeting_id)
);

CREATE TABLE meeting_person (
  collection_id TEXT NOT NULL,
  meeting_id    TEXT NOT NULL,
  person_id     TEXT NOT NULL,
  PRIMARY KEY (meeting_id, person_id),
  FOREIGN KEY (collection_id, meeting_id) REFERENCES meeting (collection_id, meeting_id),
  FOREIGN KEY (collection_id, person_id) REFERENCES person (collection_id, person_id)
);

-- Every arrival is recorded, including the ones that were refused. Append only.
CREATE TABLE ingest_event (
  ingest_event_id  TEXT PRIMARY KEY,
  collection_id    TEXT NOT NULL REFERENCES collection (collection_id),
  source_system_id TEXT NOT NULL REFERENCES source_system (source_system_id),
  document_id      TEXT REFERENCES document (document_id),
  content_sha256   TEXT NOT NULL,
  outcome          TEXT NOT NULL CHECK (outcome IN ('stored', 'duplicate', 'refused')),
  reason           TEXT,
  received_at      TEXT NOT NULL,
  CHECK (outcome <> 'refused' OR reason IS NOT NULL),
  CHECK (outcome = 'refused' OR document_id IS NOT NULL)
);

-- Reverse lookups. A foreign key is indexed on the parent side only, so "which documents
-- carry this label" and "which documents belong to this project" need their own index.
CREATE INDEX document_label_by_label ON document_label (collection_id, label_id, status);
CREATE INDEX document_organisation_by_org ON document_organisation (collection_id, organisation_id);
CREATE INDEX document_person_by_person ON document_person (collection_id, person_id);
CREATE INDEX document_project_by_project ON document_project (collection_id, project_id);
CREATE INDEX document_product_by_product ON document_product (collection_id, product_id);
CREATE INDEX document_meeting_by_meeting ON document_meeting (collection_id, meeting_id);
CREATE INDEX ingest_event_by_collection ON ingest_event (collection_id, received_at);
