# 2026-12-02 - freeroute Next build, catalog stays stage 1

Preflight: PARTIAL. The gate was measured on 2026-10-05
(`docs/subagents_findings/2026-10-05-freeroute-stage2.md`,
`ecosystem/overlays/freeroute/PLAN.md`). This session re-ran the gate on both
trees and ran `npm run build`. KB `D:\Netie-KB` is absent here. No subagents.
Nothing below is stage 3, and nothing is sellable. `freeroute-9router` was not
touched. Subscription-login providers stay disabled.

Pin: `diegosouzapw/OmniRoute` at `23a11484862b3bb589a55e85b00e4ac53ffeb234`
(catalog `23a1148486`). Cloned with `python3 scripts/ecosystem.py clone freeroute`.
Node `v22.23.4`, npm `10.9.9`, from the nvm prefix, for install, tests, typecheck,
and the build. `NODE_OPTIONS` was unset. `OMNIROUTE_USE_TURBOPACK` was unset, so
`npm run build` used Turbopack, which is the script's default.

## Trees

| tree | how | git tree | LICENSE sha256 |
|---|---|---|---|
| stage 1 | `git apply` of `0001-rebrand.patch` only | `c56be3857764796fb58ce85a2b2b22971ce12e52` | `5f3caa52b2c2ce5dfb40c85404a370d23b6dc3e26a1447d17dc7e56f773b91de` |
| full series | `python3 scripts/ecosystem.py apply freeroute` (`0001` then `0002`) | `dcdfd4c34da4456843e6ce50c235635627d39577` | same |

Both LICENSE hashes equal the catalog row. The full-series short hash
`dcdfd4c34da4` matches the 2026-11-20 replay. Hashes are `git add -A && git write-tree`
on the applied source, before `npm ci`. `node_modules` is not in the hash.

## Gate

Command, the upstream unit runner without `--max-old-space-size`, concurrency 1:

```
DISABLE_SQLITE_AUTO_BACKUP=true node --import tsx/esm \
  --import ./open-sse/utils/setupPolyfill.ts \
  --import ./tests/_setup/isolateDataDir.ts \
  --test --test-force-exit --test-concurrency=1 <files>
```

16 files named in PLAN.md, under `tests/unit/`: routing-strategies,
combo-routing-engine, circuit-breaker-failure-kind, connection-circuit-breaker,
settings-schema-routing-strategies, canonical-provider-order,
provider-alias-uniqueness, provider-alias-transitive-5918,
provider-registry-models-guard, passthrough-provider-aliases,
provider-registry-github-copilot-targetformat, cursor-apikey-provider,
agy-provider, providers-page-utils, models-catalog-route,
models-catalog-model-exposure-list. `providers-page-utils` is
`providers-page-utils.test.ts`, not the kimi sibling. The new gate file is
`tests/unit/netie-subscription-login-gate.test.ts`. On the stage 1 tree that
file is not in the overlay, so it was copied in for the red run only and removed
after. It is not part of the stage 1 tree hash.

| tree | flag | tests | pass | fail | skipped | exit |
|---|---|---|---|---|---|---|
| stage 1, 16 files | absent | 296 | 296 | 0 | 0 | 0 |
| stage 1, gate file | absent | 4 | 0 | 4 | 0 | 1 |
| full series, 16 files | absent | 296 | 251 | 45 | 0 | 1 |
| full series, 16 files | `NETIE_ALLOW_SUBSCRIPTION_LOGIN=1` | 296 | 296 | 0 | 0 | 0 |
| full series, gate file | absent | 4 | 4 | 0 | 0 | 0 |

The October note, on Node 22.22.0, counted 294 / 250 fail-44 / 294 for the 16
files. This runner reports 296 / 251 fail-45 / 296. Same files. Every failure
with the flag absent passes when the flag is `1`. The failures are presence
assertions for gated providers: agy, cursor-api, github targetFormat rows,
claude and antigravity aliases in the models catalog, web-cookie taxonomy, and
the combo SLA test whose candidate list names `claude/claude-sonnet-4-6`
(expected `gemini/gemini-2.5-flash`, actual that claude id). None were skipped
or edited. The gate file's four tests all ran on stage 1 and failed, then all
four passed on the full series.

Typecheck, run because a stage claim may not skip it, and not used as a stand-in
for the build:

| check | stage 1 | full series |
|---|---|---|
| `tsc --pretty false -p tsconfig.typecheck-core.json` | exit 0 | exit 0 |
| `npm run check:open-sse-typecheck` | exit 0, 0 errors | exit 0, 0 errors |

## F1. `npm run build` was killed by the workload cgroup

- **Expected:** `npm run build` exits 0 on the full series (PLAN.md: both trees,
  in a box with more than 12 GB for the build process) before catalog stage moves
  to 2.
- **Actual:** exit 1. The kernel killed `next-build` during "Creating an
  optimized production build". npm itself was not signalled; it returned 1 after
  the child died. No stage 1 build was started after this kill. PLAN.md requires
  both trees, and one kill already refuses stage 2.
- **Peak RSS:** build-tree sum of `VmRSS` peaked at 15185740 KiB (14.482 GiB).
  The largest single process sampled was `next-build` at 14390996 KiB (13.724 GiB).
  dmesg anon-rss of the killed process was 14392136 kB, pid 6009.
- **OOM:** yes. Workload cgroup `memory.max` is 15706882048 bytes (14.628 GiB).
  `memory.peak` reached that max. `memory.events` went `oom 0` to `oom 1` and
  `oom_kill 0` to `oom_kill 1` (`max` counter 20055). dmesg:
  `oom-kill:constraint=CONSTRAINT_MEMCG` and
  `Memory cgroup out of memory: Killed process 6009 (next-build (v16) ... anon-rss:14392136kB ... oom_score_adj:1000`.
- **Balloon:** not the cause. At boot, `balloon_inflate` was 2621440 pages and
  `balloon_deflate` was 0 (10 GiB held, 4 KiB pages) inside MemTotal 16387328 kB,
  with process RSS under 1 GiB, so `MemAvailable` looked small. By the kill,
  inflate and deflate were both 2621440 (net balloon 0). The cgroup limit was
  what the process hit.
- **Score:** the sampler set `oom_score_adj` to 1000 on the build tree so the
  killer would pick `next-build` and the session could write this file. The
  cgroup was already at `memory.max` and the process was still growing. The score
  chose the victim. It did not create the shortage, and it is not a passing build.
- **Not done:** no `NODE_OPTIONS`, no Turbopack opt-out, no deleted successful
  build. `.build` and `.next` were removed only before the run, and they were
  empty. The log never printed a compiled or finished line.
- **Repro:** `python3 scripts/ecosystem.py clone freeroute DIR && python3 scripts/ecosystem.py apply freeroute DIR`,
  then `npm ci` and `npm run build` on Node 22.23.4. Watch
  `memory.events` `oom_kill` and `dmesg` for `Killed process` `next-build`.
- **Root-cause class:** cgroup capacity. The guest balloon had already returned
  its pages. Same class as the 2026-10-05 kill at about 11.6 GB on a 15 GB box.
  This box's hard cap is the workload cgroup at 14.628 GiB, and the compile
  passed the old kill point and died at 13.7 GiB anon-rss.
- **Invariant:** a killed build is not a pass. Do not weaken the command to force
  a green exit. Catalog stage stays 1.

## Left as it was

`ecosystem/catalog.json` freeroute `stage` is still 1. `ECOSYSTEM.md` was not
regenerated. PLAN.md is still the 2026-10-05 contract. OpenVault custody is still
the contract in that plan, not a wired client. Vendor terms for Claude Code,
Codex, Copilot, Cursor, and Antigravity are still not counsel-reviewed.

`make ci` on this commit: FAIL in `scripts/test_sibling_patches.py` only
(10 tests, constructor `test.yml` already present, Cortex, DMS, OpenVault,
Pointer, and Control hunks rejected, Netie-KB clone 404). That file is the
pre-existing failure recorded in `STATUS.md` (measured 2026-09-26). Docs ASCII
and the other `scripts/test_*.py` files passed. This finding does not change
those patches.
