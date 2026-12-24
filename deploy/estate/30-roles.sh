#!/bin/sh
# Runs once, on first start, after the schema and row security files.
set -eu
: "${NETIE_APP_PASSWORD:?set NETIE_APP_PASSWORD}"
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v app_role=netie_app -v app_password="$NETIE_APP_PASSWORD" -f /estate/roles.sql
