# 2026-12-02 - socle merge re-measure: blockers still hold

Preflight: `STATUS.md` read. `.cursor/AGENTS.md` read; agent-bus skill loaded.
Closeout `docs/subagents_findings/2026-11-20-wave2-close.md` section F1 read from
`origin/claude/stage2-freeide-ext` at `ed04281` (that file is not on `main`).
PREFLIGHT: PARTIAL (KB `D:\Netie-KB` absent in this box).

Asked: merge the scale build onto a platform branch from `origin/main` only if
H-1, H-2, and the Cortex chat ruling A/B/C are gone. Take `#63`'s head, which
contains `#59`. Short answer: not merged. No merge commit.

## Heads measured 2026-12-02

Fetched `origin`. Open drafts, then `get` on `#59` and `#63`:

| PR | Head | Base | Draft | mergeable | governed-docs |
|---|---|---|---|---|---|
| #59 | `claude/friendly-feynman-x4hd1v` `619fe0f143910d56724477091ab7ff671a7f251d` | `main` `1a0a40d` | yes | true, clean | success (check run 136024320373) |
| #63 | `claude/recut2` `7a877755aa701f1ee746e4f09610bdc73c756d10` | #59 branch `619fe0f` | yes | true, clean | success (check run 136083265134) |

`619fe0f` is an ancestor of `7a87775` (23 commits). `#63` has zero issue
comments. `#59`'s two comments (2026-11-12) do not choose A, B, or C.
`origin/main` is `1a0a40d34acf695099e4f6a8d75b67a9e385f729`. These two heads
match the SHAs the closeout already cited for `#59`; `#63` has not moved off
`7a87775` since the recut memo.

## F1. H-1 still holds

- **Expected:** `constructor-engine-order.patch` and `cortex-role-execute.patch`
  no longer edit a test the sibling wrote (proposed DR rule 1).
- **Actual on #59 (`619fe0f`):** both still do.
  - `docs/patches/constructor-engine-order.patch` line 93 is
    `diff --git a/tests/pages-honesty.test.js`. Lines 101-111 rename the
    sibling test and flip `appAt < engineAt` to `engineAt < appAt`.
  - `docs/patches/cortex-role-execute.patch` line 96 is
    `diff --git a/tests/dms/test_f2_chat.py`. Lines 104-123 add
    `headers={"X-API-Key": "pytest-steward-key"}` to the three chat calls.
  - The rule those edits break is
    `docs/decisions/DR-PROPOSED-parked-patches-yield-to-sibling-tests.md`
    lines 62-63. Line 14 still says merging PR #59 accepts that rule.
- **Actual on #63 (`7a87775`), the tree a merge of that head would land:**
  the constructor half is gone. The Cortex half is not.
  - `docs/patches/constructor-engine-order.patch` is absent on this commit.
    `git grep pages-honesty` under `docs/patches/` is empty.
    `scripts/test_sibling_patches.py` line 71 requires
    `tests/pages-honesty.test.js` in the pin's test list, and lines 77-80
    fail the gate if any sibling test file changes.
  - `docs/patches/cortex-role-execute.patch` line 96 still diffs
    `tests/dms/test_f2_chat.py`. Lines 104-123 are the same key-header edit.
    Last commit that touched that patch: `71eb2a0`.
  - `docs/subagents_findings/2026-11-20-recut2-cortex.md` lines 107-112 say
    rule 1 expected no edit of a test Cortex wrote, and that this edit was
    already in the #59 patch. Line 235: the verifier left the patch unchanged.
- **Repro:** `git grep -n test_f2_chat origin/claude/recut2 -- docs/patches/cortex-role-execute.patch`
  and `git cat-file -e origin/claude/recut2:docs/patches/constructor-engine-order.patch`
  (the path is absent).
- **Root-cause class:** one named edit was removed on the recut; the other is
  still in the tree.
- **Invariant:** a parked patch may not edit a test the sibling wrote.

## F2. H-2 still holds

- **Expected:** the PR's own sibling-suite counts are green, and a green
  `make ci` is not the only evidence.
- **Actual on #59:** the failing counts are still the PR's own text.
  - PR #59 body, fetched 2026-12-02, section "What the green gate hides":
    "43 of Cortex's own tests fail, 2 of OpenVault's fail", in the same body
    that records the local gate as "46 script tests passed".
  - Same counts in the tree at `619fe0f`:
    `docs/decisions/DR-PROPOSED-parked-patches-yield-to-sibling-tests.md`
    lines 24-25 (43 Cortex, 2 OpenVault);
    `docs/patches/README.md` line 341 (43 Cortex failures on `304bf84`);
    `docs/subagents_findings/2026-11-12-sibling-recut.md` lines 48-49
    (43 Cortex, 2 OpenVault) and lines 53-54 (the gate cannot fail on a
    sibling regression).
  - The same DR, lines 88-89: `make ci` still runs only the gate.
- **Actual on #63:** later counts are recorded, and they do not clear H-2.
  - `docs/subagents_findings/2026-11-20-recut2-openvault.md` lines 271-272:
    unpatched 1504 passed, 0 failed; patched 1619 passed, 0 failed.
    Lines 165-166: the old cut had 2 failed. That is the recut's recorded
    OpenVault fix. This session did not re-run it.
  - `docs/subagents_findings/2026-11-20-recut2-cortex.md` lines 20-21 and
    222-223: wide suite 2729 vs 2745 passed, 0 failed; whole suite 5280 vs
    5296 passed, 0 failed. Those counts include the `test_f2_chat.py` edit.
  - Same finding lines 113-115 and 230-232: restore the pin's
    `tests/dms/test_f2_chat.py` and `test_chat_api_routes` is 1 failed,
    2 passed (`assert 401 == 200`). Line 183: `make ci` is 46 script tests
    passed. A green gate still sits beside that red sibling test unless the
    patch rewrites the test.
  - PR #63 body, fetched 2026-12-02, lane table: Cortex is "Done except F3:
    blocked (founder)" and "Unedited test: `401 == 200`".
- **Repro:** read the lines above on the two heads. This session did not
  clone the siblings or re-run their suites.
- **Root-cause class:** the gate's scope is narrower than the claim read
  into a green `make ci`.
- **Invariant:** prove a gate can fail before trusting it green.

## F3. Cortex chat ruling A/B/C is not a recorded choice

- **Expected:** the founder ruling is written down as one of A, B, or C.
- **Actual:** the options are listed and left open.
  - `docs/subagents_findings/2026-11-20-recut2-cortex.md` lines 134-147:
    A keeps the gate and the 3-header edit (what is committed now); B drops
    the chat gate; C keeps the gate out of the parked patch. Line 149
    recommends B, with C as the follow-up. Line 154: "Not decided here."
    Line 210: option B was not cut or run as a patch.
  - PR #63 body, section "Open founder decisions (not settled here)":
    "Cortex F3: keep the `chat_routes` gate (needs a 3-header edit to
    Cortex's own `tests/dms/test_f2_chat.py`) or drop it."
  - The proposed DR on both heads does not name options A, B, or C.
    `#63` has no issue comments. `#59`'s comments do not choose one.
- **Repro:** `git grep -n "Not decided here" origin/claude/recut2 -- docs/subagents_findings/2026-11-20-recut2-cortex.md`
- **Root-cause class:** a recommendation was written where a ruling was required.
- **Invariant:** an agent recommendation is not a founder choice.

## F4. #63 is still open on top of #59

- **Expected:** a socle merge takes the recut head, or it does not land #59
  by itself.
- **Actual:** #63 is an open draft. Its base is `claude/friendly-feynman-x4hd1v`
  at `619fe0f` and its head is `7a87775`. Closeout F1, lines 63-65 of
  `docs/subagents_findings/2026-11-20-wave2-close.md` on `ed04281`, already
  says merging #59 would strand that work. This session did not `gh`-merge,
  undraft, or close either PR, and did not create a local merge commit.
- **Also read, and left untouched:** #65 `claude/voice-capture` `65bc81d` is
  not contained in `7a87775`. The three `voice-capture-0001` through `0003`
  patches already on #59 are on #63 because #63 contains #59. #66 and #67
  stay open drafts onto `main`. `NETIE.md` was not edited. DR-0002 stays
  proposed.

## Measured and assumed

Measured on 2026-12-02: the SHAs, patch hunks, finding line numbers, PR
bodies, comment lists, and `governed-docs` conclusions above.

Assumed: the sibling-suite numbers in the #63 findings are the counts those
sessions wrote down. This session did not re-run Cortex, OpenVault,
constructor, dms, or Control on the #59 or #63 pins. A green `governed-docs`
check is the GitHub conclusion on those two SHAs. It is not a sibling-suite
run. `make ci` was not run on `claude/recut2` here, because the blockers
above still hold and no merge commit was created.

`make ci` on this finding branch (main `1a0a40d` plus this file and the
INDEX row): compile passed, laptop-ASCII passed, then
`scripts/test_sibling_patches.py` failed 10 of 10. The failures are `git
apply` rejects on current sibling clones (constructor `engine.js` and
`test.yml`, Control `sources.py`, Cortex `dms_query.py` and `agent_task.py`,
dms `__init__.py`, OpenVault `app.py`, Pointer `package.json`) plus
`Netie-AI/Netie-KB` clone 404. This session did not edit that test. STATUS.md
already records the same gate as red on 2026-09-26. The test was not loosened.

## Action

Not merged. This branch holds the finding only. No push to `main`.
