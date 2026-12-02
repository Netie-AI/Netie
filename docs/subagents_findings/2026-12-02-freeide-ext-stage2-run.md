# 2026-12-02 - freeide-ext stage 2, run for real

Preflight: KB `D:\Netie-KB` absent. `docs/subagents_findings/INDEX.md` and
`2026-11-20-wave2-close.md` F2 read. PREFLIGHT: PARTIAL. `STATUS.md` names another
branch, so this session did not edit it.

Branch `claude/stage2-freeide-ext`. Catalog stage before: 1. After: 2.
Not stage 3. Not sellable. Cortex tool_runner is not wired. Subscription-login
providers stay on.

## Expected vs actual

- **Expected:** stage 2 means the gate is wired and tested: red on the stage 1 tree,
  green after the patch, and every baseline pass still passes (CLAUDE.md rule 7).
- **Actual:** that held, with bun 1.4.2 from `npm pack @oven/bun-linux-x64@1.4.2`
  (`bun --version` printed `1.4.2`). The box had no `bun` on PATH before that pack.

| Step | Command | Exit | Result |
|---|---|---|---|
| clone | `python3 scripts/ecosystem.py clone freeide-ext /tmp/freeide-work/W` | 0 | pin `a93088bfe237992afaf64dcc14db9a1535b1cf30` |
| apply stage 1 | `python3 scripts/ecosystem.py apply freeide-ext W` | 0 | `wip/` skipped |
| stage 1 tree | `git add -A && git write-tree` | 0 | `625d47c37a3e0a4fbb681cf2d9915cc7f6acf1b7` |
| install | `bun install --frozen-lockfile` (scripts on) | 0 | 1892 packages, 3.88s |
| unit, signing on | `bun run test:unit` in `packages/kilo-vscode` | 1 | 6637 pass, 2 skip, 41 fail, 6680 tests, 537.91s |
| unit, signing off | same, `commit.gpgsign=false` via `GIT_CONFIG_*` only | 1 | 6676 pass, 2 skip, 2 fail, 6680 tests, 148.94s |
| tests only | `git apply --include='packages/kilo-vscode/tests/*'` of the wip patch | 0 | |
| gate red | `bun test tests/unit/netie-openvault-gate.test.ts` | 1 | 1 pass, 13 fail, 14 tests |
| full patch | `git apply --binary` of the wip patch | 0 | |
| gate green | same `bun test` | 0 | 14 pass, 0 fail |
| typecheck | `bun run typecheck` | 0 | |
| lint | `bun run lint` | 0 | |
| format | `bun run format:check` | 0 | |
| knip | `bun run knip` | 0 | |
| kilo change | `bun run check-kilocode-change` | 0 | |
| bundle | `bun run bundle` | 0 | `dist/netie-openvault-gate.js` imports, `id` `netie-openvault-gate`, `server` is a function |
| CLI, no flag | `bun run prepare:cli-binary` | 1 | no Zig: bubblewrap helper refused |
| CLI, plan flag | `KILO_SKIP_BUNDLED_BWRAP=1 bun run prepare:cli-binary` | 0 | smoke test `0.0.0--202612021249`; patchelf missing, interpreter fix skipped |
| unit after | `bun run test:unit` with signing off | 1 | 6690 pass, 2 skip, 2 fail, 6694 tests, 147.04s |
| replay | fresh `clone` + `apply` (both patches, no `--binary` flag) | 0 | tree `685d44468c589e5f73af30060fc9f5e281a6b297` |

LICENSE sha256 before and after apply:
`8a088af74e19c37e62906321b1072f593113058ed9eae507d899d41e6e5e5bb4`.
Both copyright lines are present: `Copyright (c) 2026 Kilo Code` and
`Copyright (c) 2025 opencode`.

The unit exit stays 1 because of 2 failures that are the same on both trees.
The 14 new tests are the whole difference (6680 to 6694). Baseline passes still pass.

## F1. Signing and `/workspace` are why the unit exit is 1

- **Expected:** the plan's baseline, 1 fail (`orphan-size`).
- **Actual, signing left on:** 41 fail. The failures are git hooks timing out at 5s.
  `commit.gpgsign=true` is set in the agent git config. `git-transfer` alone was 15 pass
  and 5 fail; with `commit.gpgsign=false` in the process environment (the git config file
  was not edited) that file was 20 pass in 385ms.
- **Actual, signing off:** 2 fail, both in `tests/unit/kilo-provider-followup.test.ts`.
  This box has `/workspace` -> `/agent/repos/Netie`. `git -C /workspace rev-parse
  --show-toplevel` returns `/agent/repos/Netie`, so a test that uses `/workspace` as a
  fake project root sees a real git checkout. Same 2 names fail after the patch.
- **Repro:** `readlink -f /workspace`, then the two `bun test` commands above.
- **Root-cause class:** the measuring box, not the gate.
- **Invariant:** a measurement names its toolchain. These two are not a stage 2 failure
  and not a reason to skip the suite.

## F2. The parked gate runs, and `apply` now picks it up

- **Expected:** red on stage 1, green after, then the patch moves into the series.
- **Actual:** 13 fail and 1 pass (the V2 guard) on stage 1 with only `tests/` applied.
  14 pass after the patch. `ecosystem.py apply` globs `*.patch` in the overlay directory
  only, so `wip/0002-gate.patch` stayed out until this run. It is now
  `0002-gate.patch` (17 files). The attribution text that said the patch had never run
  was rewritten after the unit suite; `packages/kilo-vscode` src and tests match the
  tree that was tested. Replay tree `685d44468c589e5f73af30060fc9f5e281a6b297` (the
  2026-11-20 unrun cut was `69e9ee6bf406`).
- **Repro:** section 4 of `ecosystem/overlays/freeide-ext/PLAN.md`, bun 1.4.2.
- **Root-cause class:** the earlier block was environment policy (auto mode refused
  `bun`). This session was not refused. The stage was not raised by disabling the gate
  or by skipping the tests.
- **Invariant:** prove a gate can fail before trusting it green. A stage number is a claim.

## Not claimed

- Stage 3, a vsix, or an install into VS Code.
- Case 8 (real backend, fake OpenVault, a refused `bash`). A hook that throws stops the
  tool is still read from `session/tools.ts`, not measured.
- The review-round-2 medium: the start guard checks that `dist/netie-openvault-gate.js`
  exists, not that it imports. This session imported the bundle once from the shell.
  That is not the guard.
- `prepare:cli-binary` without `KILO_SKIP_BUNDLED_BWRAP=1`. No Zig here. The skip flag
  does not build the bubblewrap helper.
- Cortex tool_runner. Subscription-login providers off.
- A full freeide `bun test --timeout 30000` (the 2026-10-05 run was about 18 minutes).
  This session re-ran only `packages/opencode` `bun test test/netie/openvault-gate.test.ts`.

## F3. freeide `post()` now refuses a non-2xx body that says allowed

- **Expected:** only a 2xx JSON reply with `allowed: true` lets a tool run (wave 2 close F6).
- **Actual before the condition:** with bun 1.3.14 (`packageManager` on the pin), the gate
  file was 9 pass, 0 fail, exit 0. After adding the 500-with-`allowed: true` case and
  before `!res.ok`: 9 pass, 1 fail, exit 1. The failure was `expected the tool to refuse`,
  so the command ran.
- **Actual after:** `if (!res.ok || verdict["allowed"] !== true)` in
  `packages/opencode/src/netie/openvault.ts`, plus that one test. Gate file 10 pass,
  0 fail, exit 0, on the edited tree and again on a fresh `clone` + `apply` of the recut
  patch. Tree `130a59c674e845ec8a5e2de391f74ff061cac0d0`. LICENSE sha256 unchanged
  `625f0f619133f89bbbb2abe37369613dfa1885eba1e50d02170deb62bb42cb6b`. The copyright line
  `Copyright (c) 2025 opencode` is still the only one in that file.
- **Repro:** `bun test test/netie/openvault-gate.test.ts` in `packages/opencode`, bun 1.3.14.
- **Root-cause class:** a fail-closed check that read the body and trusted it without the
  transport status.
- **Invariant:** say what is measured. The old "fails closed" line did not cover this case.

## make ci

`make ci` did not pass. `python3 -m compileall -q scripts netie` passed.
`scripts/check_docs.py` failed in `test_sibling_patches.py`:
`test_kb_netie_index_applies_on_main` cannot clone
`https://github.com/Netie-AI/Netie-KB.git` (`remote: Repository not found`, git exit 128).
`gh repo view Netie-AI/Netie-KB` does not resolve a repository. That clone is not this
change. The first `make ci` also failed `test_openvault_patches_apply_on_main` because
`uv` was not installed. With `uv` 0.13.12 on `PATH`, that test passes (12.6s). Every
other `scripts/test_*.py` was run on its own and exited 0. `check_docs.py` stops at the
first failing file, so it did not itself run the test files that sort after
`test_sibling_patches.py`.

## Replay

`python3 scripts/ecosystem.py clone freeide-ext /tmp/freeide-work/R` then `apply`.
`git add -A && git write-tree` equals the cut. LICENSE hash unchanged.
