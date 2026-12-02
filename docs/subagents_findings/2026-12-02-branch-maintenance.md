# 2026-12-02 - branch maintenance

Measured 2026-12-02 from `claude/ledger-f-tbd-45-57` at `8c7ff85`, after `git fetch origin --prune`.
Laptop-ASCII. No PR was merged, closed, or undrafted. No push to `main`.

## Expected vs actual

Expected: every remote head and every open PR has a head SHA, a CI conclusion, and a one-line merge blocker. The one red check (`#67` `governed-docs`) is fixed in this repo if the fix does not weaken a gate.

Actual: 9 remote heads, 6 open pull requests (all drafts), 0 open issues. Five draft PRs are green. `#67` is red. `main` is red for an older, different reason. The two backup refs have no workflow run. No in-repo change makes `#67` green without a credential for private `Netie-KB`, and none was made. `scripts/test_sibling_patches.py` is unchanged.

## Root cause class

Missing credential. `Netie-KB` is private. `docs-ci` clones it over HTTPS with no token. The test fails closed. That is the gate, not a bad assertion.

Invariant: `test_kb_netie_index_applies_on_main` must clone pin `10356e5`, apply `kb-netie-index.patch`, and run `tests/test_netie_index.py`. Exit 128 from `git fetch` is a failure. A missing username is not a pass. Dropping the pin to match `main`'s live-`main` clone would weaken the sibling-SHA gate.

## Remote heads

`docs-ci` runs on `push` to `main` and on `pull_request` only. Conclusion is the latest `governed-docs` run on that ref. "no run" means `gh run list` returned none.

| Ref | Head | CI | Merge blocker |
|---|---|---|---|
| `main` | `1a0a40d` | failure, run 42134639685, 2026-11-06 | No open PR. `governed-docs` red: 9 sibling tests fail because patches miss live HEAD. `test_kb_netie_index_applies_on_main` was not one of the 9. |
| `backup/laptop-2026-12-02/c-netie-src-Netie-prd-claude-ledger-f-tbd-45-57` | `bd80c12` | no run | Backup ref, not a PR. Contained in `#67`. Workflow does not run on this ref. |
| `backup/laptop-2026-12-02/c-netie-src-wt-netie-ledger-claude-ledger-f-tbd-45-57` | `ac651e7` | no run | Backup ref, not a PR. Not contained in current `#67`. Workflow does not run on this ref. |
| `claude/friendly-feynman-x4hd1v` | `619fe0f` | success, run 44656624873, 2026-11-20 | PR `#59` draft into `main`, MERGEABLE. Socle merge is another session. |
| `claude/ledger-f-tbd-45-57` | `8c7ff85` | failure, run 46879864987, 2026-12-02 | PR `#67` draft into `main`, MERGEABLE, `mergeStateStatus` UNSTABLE. `governed-docs` red: private KB, no token. |
| `claude/prd-f-tbd-19-harness` | `5a2f283` | success, run 46827328103, 2026-12-02 | PR `#66` draft into `main`, MERGEABLE. |
| `claude/recut2` | `7a87775` | success, run 44674584462, 2026-11-20 | PR `#63` draft into `claude/friendly-feynman-x4hd1v`, MERGEABLE. Do not merge here. |
| `claude/stage2-freeide-ext` | `ed04281` | success, run 46827565508, 2026-12-02 | PR `#64` draft into `main`, MERGEABLE. |
| `claude/voice-capture` | `65bc81d` | success, run 44672188134, 2026-11-20 | PR `#65` draft into `claude/friendly-feynman-x4hd1v`, MERGEABLE. |

Open items re-checked: 6 open PRs, all drafts (`#59`, `#63`, `#64`, `#65`, `#66`, `#67`). 0 open issues. Closed recut-lane drafts `#60`, `#61`, `#62` are not open.

## #67 cause

Run 46879864987 on `8c7ff85`: `test_sibling_patches.py` `.......F..`. `test_kb_netie_index_applies_on_main` line 764, `AssertionError: 128 != 0`, stderr `fatal: could not read Username for 'https://github.com': No such device or address`. The other nine tests in that file passed. They clone public siblings.

The KB test calls `_clone_pinned` on `https://github.com/Netie-AI/Netie-KB.git` at `SIBLING_PINS["kb"]` = `10356e58d1606b9b6bc2131edebc84bd0e42ab50`, then `git apply` of `docs/patches/kb-netie-index.patch`, then `python3 tests/test_netie_index.py`.

`Netie-KB` is private (`visibility: private`, `updated_at` 2026-12-02T06:51:02Z). Pin `10356e5` still exists (2026-08-27, "fix(kb): stop dating INDEX.md so CI git diff stays clean (#1)"). `docs/ACCESS.md` and `TAS/ESTATE-GAP.md` still call that clone public. That sentence is stale. This note does not edit those files.

`.github/workflows/docs-ci.yml` is the same shape on `main` and on this branch: `actions/checkout@v4`, then `python3 scripts/check_docs.py`. No `permissions` block, no secret, no token passed into `git`. `gh secret list` on this job returns HTTP 403. This job's `gh` cannot resolve `Netie-AI/Netie-KB`.

Timeline, same test bytes (`git diff 5a2f283 HEAD -- scripts/test_sibling_patches.py` is empty; `1839397` and `8c7ff85` match):

- 2026-12-02 06:43 UTC, `#67` sha `1839397`, run 46826906729, success, "46 script tests passed".
- 2026-12-02 06:47 UTC, `#66` sha `5a2f283`, run 46827328103, success.
- 2026-12-02 06:49 UTC, `#64` sha `ed04281`, run 46827565508, success.
- 2026-12-02 06:51 UTC, `Netie-KB` `updated_at`.
- 2026-12-02 07:04 UTC, `#67` sha `ba8ba68`, run 46829529988, failure. That commit edits only `Software Blueprint/DMS/PRD-001-governed-answers-over-your-own-data.md` (2 insertions, 1 deletion). First red run with the username error.
- Later `#67` runs, including 46879864987, fail the same way.

`origin/main` (`1a0a40d`) is an ancestor of `8c7ff85` (merge-base is `1a0a40d`). Merging `main` changes nothing. There is no later commit on `main` to cherry-pick.

`main`'s copy of the test (still the one that ran in 42134639685) is `git clone --depth 1 --branch main` with no pin and no token. That clone was not among the 9 failures, so it succeeded on 2026-11-06, when the repo was reachable anonymously. It is not an auth mechanism. Using it now would test live `main` instead of pin `10356e5` and would still have no credential. Not taken.

Local repro, 2026-12-02, `GIT_TERMINAL_PROMPT=0`, same test: exit 128, `remote: Repository not found.` This VM rewrites `https://github.com/` to a token that GitHub refuses for `Netie-KB`. CI has no rewrite, so git asks for a username and the runner has no tty. Both are "no credential that can see this private repo."

## Local make ci

`docs-ci` installs `uv`. This VM did not have it; OpenVault then failed with `uv required` before the install. After `uv` was on PATH, `make ci` still exits 1. Compileall passed. `check_docs.py` passed the file and laptop-ASCII checks, then `test_sibling_patches.py` printed `.......F..` (10 tests, 1 failure). The only failure is `test_kb_netie_index_applies_on_main`, same exit 128, `Repository not found.` That matches GitHub's `.......F..` on run 46879864987, with a different stderr line for the same refusal. Not a green gate. No fix commit.

## What was not done

No token was added. The test was not skipped, not mocked, and not changed to treat a missing credential as success. No F-TBD row was rewritten. `#59` and `#63` were not merged.
