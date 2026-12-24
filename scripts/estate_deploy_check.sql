-- Assertions for `python3 scripts/estate_ontology.py pg-deploy-check`.
-- The database was built the way deploy/estate builds it (schema, row security, roles)
-- and the seed was loaded by the owner. Everything below runs as the application role.

SET ROLE :"app_role";

DO $$
DECLARE n int;
BEGIN
  -- No collection set: nothing is visible.
  SELECT count(*) INTO n FROM document;
  IF n <> 0 THEN RAISE EXCEPTION 'CHECK FAILED: % documents visible with no collection set', n; END IF;

  PERFORM set_config('netie.collection_id', 'netie-public', false);
  SELECT count(*) INTO n FROM document;
  IF n < 60 THEN RAISE EXCEPTION 'CHECK FAILED: seed has % public documents, want 60 or more', n; END IF;
  SELECT count(*) INTO n FROM document d WHERE NOT EXISTS (
    SELECT 1 FROM document_label dl JOIN label l ON l.label_id = dl.label_id
    WHERE dl.document_id = d.document_id AND l.facet = 'doc_type' AND dl.status = 'applied');
  IF n <> 0 THEN RAISE EXCEPTION 'CHECK FAILED: % seeded documents have no type', n; END IF;
  SELECT count(*) INTO n FROM document_product;
  IF n < 10 THEN RAISE EXCEPTION 'CHECK FAILED: only % product links', n; END IF;

  -- The internal collection is a different world. It starts empty.
  PERFORM set_config('netie.collection_id', 'netie', false);
  SELECT count(*) INTO n FROM document;
  IF n <> 0 THEN RAISE EXCEPTION 'CHECK FAILED: internal collection sees % public documents', n; END IF;
  SELECT count(*) INTO n FROM document_label;
  IF n <> 0 THEN RAISE EXCEPTION 'CHECK FAILED: internal collection sees % public labels', n; END IF;

  -- The application role cannot delete, cannot rewrite the arrival log, cannot add labels
  -- to the taxonomy and cannot create a collection.
  BEGIN
    DELETE FROM document;
    RAISE EXCEPTION 'CHECK FAILED: application role may delete documents';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
  BEGIN
    UPDATE ingest_event SET outcome = 'stored';
    RAISE EXCEPTION 'CHECK FAILED: application role may rewrite the arrival log';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
  BEGIN
    INSERT INTO label VALUES ('doc_type:invented', 'doc_type', 'invented', NULL, 'by an app');
    RAISE EXCEPTION 'CHECK FAILED: application role may add a label to the taxonomy';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
  BEGIN
    INSERT INTO collection VALUES ('rogue', 'Rogue', 'nobody', 'public');
    RAISE EXCEPTION 'CHECK FAILED: application role may create a collection';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;

  -- It can file a document into the collection it is in, and only there.
  INSERT INTO document VALUES ('probe', 'netie', 'repo-netie', 'Probe', repeat('b', 64), 'blob/probe',
                               NULL, NULL, NULL, 'now');
  BEGIN
    INSERT INTO document VALUES ('probe2', 'netie-public', 'repo-netie', 'Probe', repeat('c', 64),
                                 'blob/probe2', NULL, NULL, NULL, 'now');
    RAISE EXCEPTION 'CHECK FAILED: application role wrote into another collection';
  EXCEPTION WHEN insufficient_privilege THEN NULL;
  END;
END $$;

RESET ROLE;
SELECT 'ESTATE_DEPLOY_CHECK_OK' AS result;
