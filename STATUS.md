# STATUS - Netie constitution repo

**Updated:** 2026-12-27 · `NETIE.md` 1.5 and DR-0006 (who each product is for) accepted by the founder.

**Local gate:** `make ci` (same as GitHub `docs-ci`). `make drift` is network, not ci.

## Now

- **Product map (DR-0006, accepted):** sell one bundle to companies; personal edition later; founder's own tools never sold. 0 paying customers. Next gate is G0, the paperwork to sign and invoice.
- **Running in preview on the founder's server:** Crew, DMS, Deck Engine, Meetings. **Public demo:** drawing reader at `drawings.netie.ai`, for review only, measured on 24 made-up sheets.
- **Bug log (DR-0005, accepted):** `BUGS.md` in each product repo. Shared rules (DR-0007, proposed): `rules/SHARED_RULES.md` is reference, not a seventh file; `make ci` runs `python3 scripts/bug_log.py check`; `python3 scripts/rule_drift.py` reports stamp drift on public remotes.
- GitHub `docs-ci` on `main` was green through `8eb2d18`. `a8e895b` through `1a0a40d` failed ~28s (real): sibling clones hit live HEAD that drifted past the patches. Tests and `apply_product_patches.py` pin the SHAs the patches were re-cut on (2026-11-12): constructor `bfc7d3b`, OpenVault `3ba51cd`, Cortex `304bf84`, dms `ebe65cc`, Pointer `b42b98d`, control `93959c6`, KB `10356e5`. Live HEAD 2026-10-30: constructor `bfc7d3b`, OpenVault `3ba51cd`, Cortex `2deb09c`, dms `1411323`, Pointer `b42b98d`, control `93959c6` (KB still `10356e5`). Push 403. Do not claim those patches apply on live HEAD.
- DR-0002 is on main (**proposed**): `ecosystem/catalog.json` 21 upstreams, 13 stage 1 overlays. Overlay replay byte-identical on 3 upstreams. Nothing sellable yet. n8n / Dify / Open WebUI / NadirClaw / Routerly not forkable. OpenWork `ee/` stripped.
- `README.md` / `AGENTS.md` / `CLAUDE.md` bind agents to `NETIE.md`. Crew wrap stays **3/10**. HT1 not done. Score stays **2/10**. C2/MIN_TESTS stand.

- 2026-11-20: five recut-2 sessions in flight (Cortex, OpenVault, constructor, Control, dms), each on `claude/recut2-<lane>` stacked on PR #59, under `docs/decisions/DR-PROPOSED-parked-patches-yield-to-sibling-tests.md`. The bar is the sibling's own suite, unpatched vs patched on the pin, not only the gate. Nothing from them is merged yet. Shape and rulings: `docs/subagents_findings/2026-11-20-wave3-sessions.md`.
- Company handbook and outbound (DR-0003, **accepted** 2026-12-24; PRD-003, draft): `docs/company/` reference pages, site renderer `scripts/build_handbook.py` (target `wiki.netie.ai`, not deployed), outbound pipeline in `exposure/` with sending off. Measured 2026-12-10: exposure 70 tests pass, 12 of 12 guard mutations caught. No touch sent, no customer, handbook is method not experience. This is a third front against the two-epic WIP law.
- Company database and estate ontology (DR-0004, **accepted** 2026-12-24): `scripts/estate_schema.sql` is the ontology (20 objects, 37 links, generated to `ecosystem/ESTATE-ONTOLOGY.md`), with an ingest and label contract in `netie.estate`, an isolated install in `deploy/estate/` and a seed that files this repo's 64 governed documents. Measured 2026-12-11: 24 SQLite tests, PostgreSQL 16 contract and deploy checks passed, 25 of 25 guard mutations caught, 1,000,000 documents loaded and queried under row security (figures in the DR). Decisions 1 to 4 closed. Running on the NAS since 2026-12-11 (64 documents). Paperless bridge `scripts/estate_paperless.py` tested on a fake API only; the library held 0 files. No DMS code touched.

## Next (founder clicks)

1. Revoke leaked keys. 2. Contents write on product remotes + env URLs, then boot a new agent. 3. Private Netie-AI repos for first forks (freeide, freeroute, airgpt) and grant write. 4. Unresolved names in `ecosystem/ECOSYSTEM.md`. Handbook site: enable Pages (build type: Actions), custom domain `wiki.netie.ai`, DNS CNAME `wiki` -> `netie-ai.github.io`. Before any live outbound send: sender identity, mailbox and domain, and the sender's right to sell (`docs/company/SIMULATIONS.md` gaps 10 to 12).

## Later

Stage 2 per fork. Nightly `make drift`. Counsel on vendor terms. HT1. AirGPT `rag/`. Do not mint Cortex #42. Do not clone Grok Bot reconstructed.
