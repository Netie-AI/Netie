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
    'ingest_event'
  ]
  LOOP
    EXECUTE format('ALTER TABLE %I ENABLE ROW LEVEL SECURITY', t);
    EXECUTE format('ALTER TABLE %I FORCE ROW LEVEL SECURITY', t);
    EXECUTE format(
      'CREATE POLICY one_collection ON %I USING (collection_id = current_setting(''netie.collection_id'', true)) '
      'WITH CHECK (collection_id = current_setting(''netie.collection_id'', true))', t);
  END LOOP;
END $$;

-- document_label has no collection_id of its own. It follows its document.
ALTER TABLE document_label ENABLE ROW LEVEL SECURITY;
ALTER TABLE document_label FORCE ROW LEVEL SECURITY;
CREATE POLICY one_collection ON document_label
  USING (EXISTS (SELECT 1 FROM document d WHERE d.document_id = document_label.document_id))
  WITH CHECK (EXISTS (SELECT 1 FROM document d WHERE d.document_id = document_label.document_id));

-- label and source_system are shared vocabulary. Every session may read them.
