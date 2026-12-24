# STATUS - Netie constitution repo

**Branch:** `cursor/kb-clone-skip-ca9b` · **PR:** [#82](https://github.com/Netie-AI/Netie/pull/82) · **main:** `0f2b1bc` (#84 handbook safety)

**Local gate:** `make ci` (same as GitHub `docs-ci`). `make drift` is network, not ci.

## Now

- Sibling pins landed (#59 / #63 / #81). GitHub `docs-ci` on `0f2b1bc` (#84) failed ~35s (real): `test_kb_netie_index_applies_on_main` cannot clone private Netie-KB (`NETIE_KB_TOKEN` unset). Same fail as `333c16d`. This change skips that clone when git auth fails; set the secret to run it. Pages `deploy` is green (founder enabled Pages).
- DR-0003 / DR-0004 **accepted**. #84 adds the public-safety gate. DR-0002 still **proposed**. Crew wrap **3/10**. HT1 not done. Score **2/10**. C2/MIN_TESTS stand.

## Next (founder clicks)

1. Add `NETIE_KB_TOKEN` (Contents read) if the KB patch should be checked in CI. 2. Revoke leaked keys. 3. Contents write on product remotes + env URLs. 4. Create Cortex-Crew. 5. Unresolved names in `ecosystem/ECOSYSTEM.md`.

## Later

Stage 2 per fork. Nightly `make drift`. HT1. AirGPT `rag/`. Do not mint Cortex #42. Do not clone Grok Bot reconstructed.
