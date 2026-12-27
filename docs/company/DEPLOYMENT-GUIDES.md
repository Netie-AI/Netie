# Deployment guides

Owner: delivery lead
Status: draft

This page tells a deployer which Netie platform can be installed today, where its deployment document lives and how to check it is up. It points to the repo documents instead of copying their commands, because the repo is the source. Nothing here is proven at a customer site: Netie has no paying customer and the estate status says "Nothing is sellable yet".

## 1. Every platform

"Deployable today" is this page's reading of what each repo states (snapshot E). Nothing was run.

- yes: a written path and a check exist, and the repo names no blocker.
- partial: a path exists, but the repo says part is unproven or missing.
- no: no deployment document, or the repo says not to rely on it.

| Platform | What it is | Deployment doc | Check it is up | Maturity, as the repo states it | Deployable today |
|---|---|---|---|---|---|
| OpenVault | Key custody, FreeRoute routing, leave-machine gate | Image: `OpenVault/deploy/Dockerfile`. Customer host: `dms/docs/DEPLOY.md` | `GET /api/healthz` | "test-openmw 1504 passed / 7 skipped"; 57 open issues | partial |
| Cortex | Governed execution: manifest, ledger, actions, abstain | Images: `Cortex/docs/RELEASING.md`. Customer host: `dms/docs/DEPLOY.md` | `GET /health` | CI pytest "2752 passed, 10 skipped, 4 xfailed"; action registry "25 entries and 1 is invocable" | partial |
| DMS / Spaces | Evidence-backed answers over company data | `dms/docs/DEPLOY.md` | `GET /health` shows `"backend":"postgres"` | 0.1.0; host install "not yet proven on a clean VM" | partial |
| Netie Space | Windows desktop preview app | `Space/README.md` | `--doctor [--json]` | "Windows xunit 1663 passed"; "Clean machine and upgrade unverified" | partial |
| deck-engine | Renders decks and documents from a JSON spec | `deck-engine/README.md`, local run only | `GET /health` | "Working end to end on this laptop" | partial |
| netie-control | Read-only board view of Crew | None. Run line in `netie-control/STATUS.md` | `GET /healthz` reports `plane` 4 | Launchers "Not built" | no |
| Constructor | Static canvas that compiles a graph for Cortex | `constructor/docs/FDE_RUNBOOK.md` | `npm test` | Live target "HTTP 404 until Hyperlift; do not claim live" | partial (local sketch) |
| CI-Doctor | Developer CLI that reports CI failures | None. Quick start in `CI-Doctor/docs/CI_DOCTOR_PLAN.md` | None documented | No claim in the repo | no |
| Pointer | Desktop client that acts on a real screen | None. Developer run in `Pointer/README.md` | `npm test` | TAS: "treat as broken until HEAD is green" | no |
| Cassandra | Daily market research system, not in `NETIE.md` | `Cassandra/docs/DEPLOY.md` | `GET /api/health` | Status file over three months old | partial |
| landing + leads-api | The netie.ai site and its request store | `landing/deploy/nas/README.md` | `GET /api/health` returns `{"ok": true}` | No STATUS.md; image "Not digest-pinned yet" | yes (our own site) |
| exposure | CLI that drafts posts into an outbox | `Netie/exposure/README.md` | `pytest` | "Nothing is sellable yet" | yes (local CLI) |

No customer-facing product is a "yes".

## 2. The safe path and what sits outside it

`NETIE.md` section 4 fixes one request shape: app -> Cortex -> OpenVault -> run -> Cortex -> app. It adds: "Retrieval or deployment that does not pass OpenVault is unsafe."

Snapshot E finds these outside it:

- Netie Space: its AI chat posts document text to model providers with no OpenVault gate.
- CI-Doctor: sends CI logs straight to an external model (inferred).
- Cassandra: calls its own data providers.
- landing and leads-api: call no estate service.

Handbook rule: keep an outside-path product off any machine that holds customer data until its repo states the gate is wired.

## 3. Deploy at a customer site: DMS + Cortex + OpenVault

The only customer install is `dms/docs/DEPLOY.md`: a Compose appliance (Cortex and OpenVault not embedded) or a host install on one Ubuntu 24.04 VM. These steps follow the host install. Boot order: Postgres -> OpenVault (unseal) -> Cortex -> DMS -> reverse proxy.

1. Get the GO. `dms/docs/fde/DEPLOY_DAY1_CHECKLIST.md` says which steps wait for the founder, the named vault operator or the engineer. Rehearse on a scratch VM.
2. Settle the open gap in step 5 (the Cortex verify URL and bearer) with the founder first.
3. Packages, service user, database roles: "Host install" steps 1 and 2.
4. Code at a release tag, Python environments, Studio build: steps 3 and 4.
5. Settings, steward identity, launchers, serving file: step 5 and "Serving file".
6. nginx with the customer's certificate and a login: step 6.
7. Start OpenVault. The operator sets the passphrase and unseals (step 8). Start Cortex and DMS, then provision the tenant (step 7).
8. Check health on loopback:

   ```bash
   curl -fsS http://127.0.0.1:5000/api/healthz
   curl -fsS http://127.0.0.1:8010/health
   curl -fsS http://127.0.0.1:8090/health
   ```

   DMS must answer `"backend":"postgres"`. `"memory"` means nothing persists.
9. Port scan and prove run: step 9 and the acceptance checklist. Only nginx may listen off loopback.
10. Set up backups, run the scratch restore check, hand over with `dms/docs/fde/RUNBOOK.md`.

## 4. Dangerous operations

| Operation | What goes wrong | The rule |
|---|---|---|
| Binding the vault port `:5000` off loopback | The custody document states "no authentication on any route" | Never. Leave `OPENVAULT_ALLOW_PUBLIC_BIND` unset. If it happened, rotate the keys |
| No vault-home backup | "every stored provider key is lost" | Back up the whole OpenVault home. Keep the passphrase offline |
| Adding auto-unseal | A script or anyone with root opens the vault | An operator unseals by hand after every restart. Recovery is never unattended |
| Using a file that publishes on every interface | Cortex `compose.constructor.yml` maps `8010:8080` everywhere; the deck-engine and netie-control images bind `0.0.0.0` | Bind `127.0.0.1` first. Never publish 5000, 3010, 8010, 8090 or 5432 |
| Installing Netie Space near customer files | API keys sit in plaintext in `user.env` | Keep it off customer machines |
| `docker compose down -v` | Deletes the Caddy root CA | Never on a live install |
| Restoring the vault into the wrong directory | The clean-up "then deletes the only copy" | Extract into the parent directory. Never restore over a live vault or database |
| Setting `DMS_AUTH_DISABLED` or `CORTEX_DEV_MODE` | Authentication is off | Never on a real host. nginx must log people in unless `DMS_SSO=1` |
| Putting a secret in git, a ticket, a chat or a log | It leaks | Mode-600 files only. Mint every bearer on the target host |

## 5. Gaps a deployer will hit

No deployment document (snapshot E):

- netie-control: a run line only, no README.
- CI-Doctor: a local quick start only. No README, tests or CI.
- Pointer: nothing for packaging or its Worker. No installer.
- deck-engine: no document for its container, no published image.
- OpenVault: no customer deploy page in its own repo.

Unproven installs, as the repos state them:

- DMS host install: "not yet proven on a clean VM (VM-PROVE-01 pending)". Backup and restore: "not run".
- DMS Compose appliance: CI proves the TLS and config contract only.
- Netie Space installer: "Clean machine and upgrade unverified".
- Cassandra Docker: "local dev only".

Other gaps:

- The `cortex-contract` wheel "is private and on no package index"; a clean server must be handed it.
- Helm, presets and Slurm are "Not shipped". HSTS and rate limiting are "Not done here".
- The OpenVault README gives Cortex as `:8000`; DMS uses `:8010`.
- AirGPT, FreeIDE and Cortex-Crew are not in snapshot E.
- Added 2026-12-27: Crew, DMS, Deck Engine and Meetings also run on the founder's own server from scripts in a private repo. That is a test bed, not a customer install path.
- Before any customer install: their own database, keys, memory and logs, a paid model key (never a personal AI plan), and the wall test in DR-0006.

## What is measured and what is assumed

- Measured: each quoted line was read in the named repo file or in snapshot E. Test counts are the repos' own; nobody reran them.
- Assumed: "Deployable today" is a judgement from documents. Nothing was installed or started.
- Assumed: the rule in section 2 is a handbook rule, not a control that code enforces.
- Assumed: the boot order is snapshot E's inference from `dms/docs/DEPLOY.md`.
- Known conflict: TAS files are older than repo STATUS files. `NETIE.md` says STATUS is current.
- This page becomes "in use" after one clean-VM install follows section 3.

## Sources

- `docs/bin/research-2026-12/E-platform-catalogue.md` (snapshot E)
- `NETIE.md`; `STATUS.md`; `TAS/`
- `dms/docs/DEPLOY.md`; `dms/docs/fde/DEPLOY_DAY1_CHECKLIST.md`
- `OpenVault/STATUS.md`; `OpenVault/deploy/Dockerfile`; `OpenVault/docs/SECRETS_CUSTODY.md`
- `Cortex/docs/RELEASING.md`; `Cortex/compose.constructor.yml`; `Cortex/STATUS.md`
- `Space/STATUS.md`; `deck-engine/README.md`; `netie-control/STATUS.md`; `constructor/docs/FDE_RUNBOOK.md`; `Pointer/README.md`; `Cassandra/docs/DEPLOY.md`; `landing/deploy/nas/README.md`
