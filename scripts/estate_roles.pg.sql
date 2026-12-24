-- PostgreSQL only. The one role applications log in with (DR-0004).
--
-- Run with psql variables:  -v app_role=netie_app -v app_password=...
-- The role is not a superuser and cannot bypass row security, so it sees one collection
-- at a time. It cannot delete anything, and it cannot change or remove an ingest_event.
-- Seeding, migrations and deletions are done by the database owner, on purpose.

CREATE ROLE :"app_role" LOGIN PASSWORD :'app_password'
  NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE;
GRANT USAGE ON SCHEMA public TO :"app_role";
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO :"app_role";
REVOKE UPDATE ON ingest_event, collection, source_system, label FROM :"app_role";
REVOKE INSERT ON collection, source_system, label FROM :"app_role";
