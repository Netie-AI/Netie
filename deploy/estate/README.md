# Netie company database: isolated install

One PostgreSQL 16 container that holds the company knowledge base and nothing else
(DR-0004). About 15 minutes.

Not legal or security advice. Not yet run on the NAS: see "What is measured" at the end.

## Install

1. Get the repo onto the machine and go to this folder.

   ```bash
   git clone https://github.com/Netie-AI/Netie.git && cd Netie/deploy/estate
   ```

2. Set two passwords.

   ```bash
   cp .env.example .env && nano .env
   ```

3. Start it. The first start creates the schema, the row security and the `netie_app` role.

   ```bash
   docker compose up -d
   docker compose ps          # STATUS should say "healthy"
   ```

4. Load the seed: the label taxonomy, the products and this repo's own documents.
   Run from the repo root. The seed is loaded by the owner, because it writes two collections.

   ```bash
   cd ../.. && python3 scripts/estate_seed.py sql | \
     docker exec -i netie-estate-db psql -v ON_ERROR_STOP=1 -q -U estate_owner -d netie_estate
   ```

## Check it worked

```bash
docker exec -i netie-estate-db psql -U estate_owner -d netie_estate -Atc \
  "SET ROLE netie_app; SET netie.collection_id='netie-public'; SELECT count(*) FROM document;"
# expect 60 or more

docker exec -i netie-estate-db psql -U estate_owner -d netie_estate -Atc \
  "SET ROLE netie_app; SELECT count(*) FROM document;"
# expect 0: with no collection set, the app role sees nothing
```

## How an application connects

- Host `127.0.0.1`, port `5433`, database `netie_estate`, user `netie_app`.
- First statement of every session: `SET netie.collection_id = '<collection>';`
- No application connects as `estate_owner`.
- No product backend connects here directly. Products go through DMS (DR-0004 rule 3).
  This login is for the DMS source connection and for the deposit interface when it exists.

## Back up and restore

```bash
docker exec netie-estate-db pg_dump -U estate_owner -Fc netie_estate > estate-$(date +%F).dump
docker exec -i netie-estate-db pg_restore -U estate_owner -d netie_estate --clean < estate-YYYY-MM-DD.dump
```

Only the database is backed up here. The files themselves live in the blob store named by
`document.blob_key`. Back that up separately.

## Dangerous operations

| Operation | What goes wrong | Rule |
|---|---|---|
| Changing the port line to `0.0.0.0` or removing `127.0.0.1:` | The database is open to the network | Never. Use Tailscale or an SSH tunnel |
| Connecting an application as `estate_owner` | The owner is a superuser and bypasses row security, so collections are no longer separated | Applications use `netie_app` only |
| `docker compose down -v` or deleting `pgdata` | Every record is gone | Take a dump first |
| `pg_restore --clean` | Replaces what is there | Restore into an empty database when unsure |
| Loading a file you have no right to hold | A collection separates data. It does not make holding it lawful | Do not load it |
| Editing the schema by hand in the running database | The generated ontology no longer matches | Change `scripts/estate_schema.sql`, render, migrate |

## What is measured and what is assumed

- Measured: the same three SQL files this folder mounts (schema, row security, roles) and
  the seed were executed on PostgreSQL 16 by `python3 scripts/estate_ontology.py
  pg-deploy-check`, and the application-role checks passed. That check runs in CI.
- Measured: `docker compose config` accepts this file.
- Not measured: the container itself. No Docker daemon was available where this was built,
  so `docker compose up` has not been run. The first run on the NAS is the test.
- Not done: nothing is deployed. On the NAS this service must be added to the Home
  launcher registry in the same commit that deploys it.
