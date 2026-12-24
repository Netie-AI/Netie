# STATUS - Netie constitution repo

**Branch:** `cursor/kb-clone-skip-ca9b` · **PR:** [#82](https://github.com/Netie-AI/Netie/pull/82) · **main:** `333c16d` (#83 employer wording)

**Local gate:** `make ci` (same as GitHub `docs-ci`). `make drift` is network, not ci.

## Now

- Sibling pins landed (#59 / #63 / #81). GitHub `docs-ci` on `333c16d` (#83) failed ~46s (real): `test_kb_netie_index_applies_on_main` cannot clone private Netie-KB (`NETIE_KB_TOKEN` unset). Same fail as `2947725`. This change skips that clone when git auth fails; set the secret to run it. Pages `deploy` 404 is Pages not enabled, not a code ticket.
- DR-0003 / DR-0004 **accepted** on #75: handbook renderer (not deployed), outbound sending off, estate schema + NAS seed. DR-0002 still **proposed**. Crew wrap **3/10**. HT1 not done. Score **2/10**. C2/MIN_TESTS stand.

## Next (founder clicks)

1. Add `NETIE_KB_TOKEN` (Contents read) if the KB patch should be checked in CI. 2. Revoke leaked keys. 3. Contents write on product remotes + env URLs. 4. Enable Pages (Actions, `wiki.netie.ai`). 5. Create Cortex-Crew. Unresolved names in `ecosystem/ECOSYSTEM.md`.

## Later

Stage 2 per fork. Nightly `make drift`. HT1. AirGPT `rag/`. Do not mint Cortex #42. Do not clone Grok Bot reconstructed.
