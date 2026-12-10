-- PostgreSQL only. Row security for the company database (DR-0004).
--
-- A session sees one collection: the one named in the setting netie.collection_id.
-- With the setting absent a session sees nothing. FORCE makes this hold for the table
-- owner too. Superusers bypass row security, so no application connects as one.
--
-- Run after estate_schema.sql, in the same schema.

DO $$
DECLARE
  t text;
BEGIN
  FOREACH t IN ARRAY ARRAY[
    'collection', 'organisation', 'person', 'product', 'project', 'deal', 'tender',
    'meeting', 'task', 'document', 'document_organisation', 'document_person',
    'document_project', 'document_product', 'document_meeting', 'meeting_person',
    'document_label', 'ingest_event'
  ]
  LOOP
    EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', t);
    EXECUTE format('ALTER TABLE %I FORCE ROW LEVEL SECURITY', t);
    EXECUTE format(
      'CREATE POLICY one_collection ON %I USING (collection_id = current_setting(''netie.collection_id'', true)) '
      'WITH CHECK (collection_id = current_setting(''netie.collection_id'', true))', t);
  END LOOP;
END $$;

-- label and source_system are shared vocabulary. Every session may read them.
