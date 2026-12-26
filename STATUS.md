# STATUS - Netie constitution repo

**Branch:** `cursor/kb-clone-skip-ca9b` · **PR:** [#82](https://github.com/Netie-AI/Netie/pull/82) · **main:** `9106930` (#88 NETIE 1.4)

**Local gate:** `make ci` (same as GitHub `docs-ci`). `make drift` is network, not ci.

## Now

- Sibling pins landed (#59 / #63 / #81). GitHub `docs-ci` on `9106930` (#88) failed ~40s (real): `test_kb_netie_index_applies_on_main` cannot clone private Netie-KB (`NETIE_KB_TOKEN` unset). Same fail as `8219a7d`. This change skips that clone when git auth fails; set the secret to run it. Pages `deploy` is green.
- NETIE.md 1.4: two doors (change the company / engineering agents). No basic drafting. Skills point at `/services/`, not `/hire`. DR-0003 / DR-0004 **accepted**. DR-0002 still **proposed**. Crew wrap **3/10**. HT1 not done. Score **2/10**. C2/MIN_TESTS stand.

## Next (founder clicks)

1. Add `NETIE_KB_TOKEN` (Contents read) if the KB patch should be checked in CI. 2. Revoke leaked keys. 3. Contents write on product remotes + env URLs. 4. Create Cortex-Crew. 5. Unresolved names in `ecosystem/ECOSYSTEM.md`.

## Later

Stage 2 per fork. Nightly `make drift`. HT1. AirGPT `rag/`. Do not mint Cortex #42. Do not clone Grok Bot reconstructed.
