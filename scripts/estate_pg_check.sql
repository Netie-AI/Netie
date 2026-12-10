-- Assertions for `python3 scripts/estate_ontology.py pg-check`. Runs inside a scratch
-- schema as a non-superuser role, because superusers bypass row security.

CREATE ROLE estate_check_reader NOLOGIN;
DO $$ BEGIN
  EXECUTE format('GRANT USAGE ON SCHEMA %I TO estate_check_reader', current_schema());
  EXECUTE format('GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA %I TO estate_check_reader', current_schema());
END $$;

SET ROLE estate_check_reader;

-- Shared vocabulary first (no row security on these two).
INSERT INTO source_system VALUES ('dropconvert', 'DropConvert', 'app');
INSERT INTO label VALUES ('l1', 'doc_type', 'meeting-minutes', NULL, 'Minutes of a meeting');
INSERT INTO label VALUES ('l2', 'domain', 'sales', NULL, 'Sales');

-- 1. With no collection set, a session can neither write nor read.
DO $$ BEGIN
  BEGIN
    INSERT INTO collection VALUES ('netie', 'Netie company', 'founder', 'internal');
    RAISE EXCEPTION 'CHECK FAILED: insert allowed with no collection set';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
END $$;

-- 2. Two collections, written by two sessions.
SET netie.collection_id = 'netie';
INSERT INTO collection VALUES ('netie', 'Netie company', 'founder', 'internal');
INSERT INTO organisation VALUES ('o1', 'netie', 'Netie', 'MY', 'self');
INSERT INTO project VALUES ('p1', 'netie', 'o1', 'Handbook', 'internal', 'active');
INSERT INTO document VALUES ('d1', 'netie', 'dropconvert', 'Minutes', repeat('a', 64), 'blob/d1', NULL, NULL, NULL, '2026-01-01T00:00:00Z');
INSERT INTO document_project VALUES ('netie', 'd1', 'p1');
INSERT INTO document_label VALUES ('netie', 'd1', 'l1', 0.95, 'model:x', 'applied', 'rule:auto>=0.90', '2026-01-01T00:00:00Z');

SET netie.collection_id = 'customer-a';
INSERT INTO collection VALUES ('customer-a', 'Customer A', 'delivery lead', 'confidential');
INSERT INTO organisation VALUES ('o2', 'customer-a', 'Customer A', 'SG', 'customer');
INSERT INTO document VALUES ('d2', 'customer-a', 'dropconvert', 'Their file', repeat('a', 64), 'blob/d2', NULL, NULL, NULL, '2026-01-01T00:00:00Z');

-- 3. A session sees only its own collection, on every scoped table.
DO $$
DECLARE n int;
BEGIN
  SELECT count(*) INTO n FROM document;
  IF n <> 1 THEN RAISE EXCEPTION 'CHECK FAILED: customer-a session sees % documents, want 1', n; END IF;
  SELECT count(*) INTO n FROM document WHERE document_id = 'd1';
  IF n <> 0 THEN RAISE EXCEPTION 'CHECK FAILED: customer-a session can read a netie document'; END IF;
  SELECT count(*) INTO n FROM document_label;
  IF n <> 0 THEN RAISE EXCEPTION 'CHECK FAILED: customer-a session can read a netie document label'; END IF;
  SELECT count(*) INTO n FROM collection;
  IF n <> 1 THEN RAISE EXCEPTION 'CHECK FAILED: customer-a session sees % collections, want 1', n; END IF;
END $$;

-- 4. A session cannot write a row into another collection.
DO $$ BEGIN
  BEGIN
    INSERT INTO organisation VALUES ('o3', 'netie', 'Planted', 'MY', 'prospect');
    RAISE EXCEPTION 'CHECK FAILED: customer-a session wrote into netie';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
END $$;

-- 5. A link cannot cross collections, even for a session that could see both ends.
RESET ROLE;
DO $$ BEGIN
  BEGIN
    INSERT INTO document_organisation VALUES ('netie', 'd1', 'o2');
    RAISE EXCEPTION 'CHECK FAILED: cross-collection link accepted';
  EXCEPTION WHEN foreign_key_violation THEN NULL;
  END;
  BEGIN
    INSERT INTO document_label VALUES ('customer-a', 'd2', 'l1', 0.95, 'model:x', 'applied', NULL, NULL);
    RAISE EXCEPTION 'CHECK FAILED: label applied with no decider';
  EXCEPTION WHEN check_violation THEN NULL;
  END;
  BEGIN
    INSERT INTO document_label VALUES ('customer-a', 'd1', 'l2', 0.5, 'model:x', 'proposed', NULL, NULL);
    RAISE EXCEPTION 'CHECK FAILED: label row filed under another collection than its document';
  EXCEPTION WHEN foreign_key_violation THEN NULL;
  END;
  BEGIN
    INSERT INTO document VALUES ('d9', 'netie', 'dropconvert', 'Copy', repeat('a', 64), 'blob/d9', NULL, NULL, NULL, '2026-01-01T00:00:00Z');
    RAISE EXCEPTION 'CHECK FAILED: duplicate content stored twice in one collection';
  EXCEPTION WHEN unique_violation THEN NULL;
  END;
END $$;

SELECT 'ESTATE_PG_CHECK_OK' AS result;
