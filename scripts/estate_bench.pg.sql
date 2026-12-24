-- Scale measurement for the company database. Not a gate: a measurement, run by hand.
--
--   createdb estate_bench && psql -d estate_bench -v ON_ERROR_STOP=1 \
--     -f scripts/estate_schema.sql -f scripts/estate_rls.pg.sql \
--     -v app_role=bench_app -v app_password=x -f scripts/estate_roles.pg.sql \
--     -f scripts/estate_bench.pg.sql
--
-- Loads 1,000,000 documents in 20 collections, 3,000,000 labels and 1,000,000 project
-- links as the owner, then times four queries as the application role, row security on.

\timing on
INSERT INTO source_system VALUES ('bench', 'Bench', 'import');
INSERT INTO collection SELECT 'c' || g, 'Collection ' || g, 'bench', 'internal' FROM generate_series(1, 20) g;
INSERT INTO label SELECT 'doc_type:t' || g, 'doc_type', 't' || g, NULL, 'bench' FROM generate_series(1, 20) g;
INSERT INTO label SELECT 'domain:d' || g, 'domain', 'd' || g, NULL, 'bench' FROM generate_series(1, 10) g;
INSERT INTO label VALUES ('sensitivity:internal', 'sensitivity', 'internal', NULL, 'bench');
INSERT INTO project SELECT 'p' || c || '-' || g, 'c' || c, NULL, 'Project ' || g, 'internal', 'active'
  FROM generate_series(1, 20) c, generate_series(1, 200) g;

\echo LOAD documents
INSERT INTO document
SELECT 'd' || i, 'c' || (i % 20 + 1), 'bench', 'Document ' || i, md5(i::text) || md5((i + 1)::text),
       'blob/' || i, 'text/markdown', 'en', NULL, '2026-01-01T00:00:00Z'
FROM generate_series(1, 1000000) i;
\echo LOAD labels
INSERT INTO document_label
SELECT 'c' || (i % 20 + 1), 'd' || i, 'doc_type:t' || (i % 7 + 1), 0.95, 'model:bench', 'applied', 'rule:auto>=0.90', 'x'
FROM generate_series(1, 1000000) i;
INSERT INTO document_label
SELECT 'c' || (i % 20 + 1), 'd' || i, 'domain:d' || (i % 10 + 1), 0.95, 'model:bench', 'applied', 'rule:auto>=0.90', 'x'
FROM generate_series(1, 1000000) i;
INSERT INTO document_label
SELECT 'c' || (i % 20 + 1), 'd' || i, 'sensitivity:internal', 1.0, 'rule:floor', 'applied', 'rule:collection_floor', 'x'
FROM generate_series(1, 1000000) i;
\echo LOAD links
INSERT INTO document_project
SELECT 'c' || (i % 20 + 1), 'd' || i, 'p' || (i % 20 + 1) || '-' || (i % 200 + 1)
FROM generate_series(1, 1000000) i;
ANALYZE;
\timing off

SELECT pg_size_pretty(pg_database_size(current_database())) AS database_size;

SET ROLE bench_app;
SET netie.collection_id = 'c7';

\echo Q1 dedupe lookup by content hash
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY ON)
SELECT document_id FROM document WHERE collection_id = 'c7' AND content_sha256 = md5('123446') || md5('123447');

\echo Q2 documents of one type in my collection
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY ON)
SELECT count(*) FROM document d JOIN document_label dl ON dl.document_id = d.document_id
WHERE dl.label_id = 'doc_type:t7' AND dl.status = 'applied';

\echo Q3 fifty documents of one project
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY ON)
SELECT d.document_id, d.title FROM document_project dp JOIN document d ON d.document_id = dp.document_id
WHERE dp.project_id = 'p7-47' ORDER BY d.document_id LIMIT 50;

\echo Q4 file one document
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY ON)
INSERT INTO document VALUES ('probe', 'c7', 'bench', 'Probe', repeat('e', 64), 'blob/probe', NULL, NULL, NULL, 'now');

\echo Q5 what a session in another collection sees of c7
SET netie.collection_id = 'c8';
SELECT count(*) AS c7_rows_visible_from_c8 FROM document WHERE collection_id = 'c7';
RESET ROLE;
