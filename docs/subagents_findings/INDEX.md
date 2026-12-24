# Subagent and session findings

One row per finding. Newest first. Each file states expected vs actual, repro, root-cause
class and the invariant it rests on. "R4 held" is a valid finding.

| Date | File | One line |
|---|---|---|
| 2026-12-02 | `2026-12-02-freeroute-build.md` | freeroute `npm run build` OOM-killed at 13.7 GiB anon-rss on a 14.6 GiB cgroup after the balloon deflated; gate 0/4 then 4/4; catalog stays stage 1 |
| 2026-11-20 | `2026-11-20-voice-capture-track.md` | Voice capture: 53 of 59 from audio (breeze) and 49 of 59 (turbo) against 57 on clean text, default kept, turbo registry repo fixed; Docker image 5.47 GB (15.2 GB with CUDA wheels), data survives rebuild, three container defects found; series replays on a fresh clone |
| 2026-11-20 | `2026-11-20-wave3-sessions.md` | Shape of wave 3: 5 patch-lane sessions (recut 2) and 2 personal-tool sessions, plus 2 workflows; the PRD agent refused the first proposal until the founder ruled; rulings quoted in `docs/decisions/DR-PROPOSED-parked-patches-yield-to-sibling-tests.md`; results appended after parent replay |
| 2026-11-12 | `2026-11-12-sibling-recut.md` (PR #59) | 6 lanes re-cut, `make ci` green (46 script tests); parent wrongly called the gate unfixable, and committed dms before its agent reported; green gate hides 43 Cortex and 2 OpenVault sibling test failures |
| 2026-11-12 | `2026-11-12-voice-capture.md` | Personal voice capture on whisper-wrap (MIT): installed and run end to end on real audio; 76 capture tests pass; 57 of 59 eval cases on Gemini free tier; review caught a stale lock file and an env line that would have published the token; off the safe path, not a catalog entry |
| 2026-10-05 | `2026-10-05-freeroute-stage2.md` | OmniRoute fork: 42 providers gated off by default (9 subscription-login, 33 web-session), proved on the /v1/models artifact; full Next build OOMs here, stage stays 1 |
| 2026-10-22 | `2026-10-22-wave2-sessions.md` | Shape of the 8 wave 2 sessions; netie-memory row contradicts ov_memory.py; parent replay: 6 of 6 stage 2 trees match (crew-harness after a restated hash); freeroute-core gate failed 1 of 17 once go test ran, fixed in 8318d9a, parent re-run green |
| 2026-10-22 | `2026-10-22-crew-agent-stage2.md` (PR #54, branch `claude/stage2-crew-agent`) | crew-agent stage 2; replay matches |
| 2026-10-22 | `2026-10-22-control-stage2.md` (PR #53, branch `claude/stage2-control`) | control stage 2; replay matches |
| 2026-10-22 | `2026-10-22-freeide-ext-stage2.md` (PR #52, branch `claude/stage2-freeide-ext`) | freeide-ext stays stage 1: bun install and test denied in its sessions |
| 2026-10-22 | `2026-10-22-crew-edge-stage2.md` (PR #51, branch `claude/stage2-crew-edge`) | crew-edge stage 2 plus a stage 3 increment; replay matches |
| 2026-10-22 | `2026-10-22-crew-harness-stage2.md` (PR #50, branch `claude/stage2-crew-harness`) | crew-harness stage 2; patch recut, finding restated both cut hashes in 7035d25, replay matches |
| 2026-10-22 | `2026-10-22-freebuild-stage2.md` (PR #49, branch `claude/stage2-freebuild`) | freebuild stage 2; replay matches |
| 2026-10-22 | `2026-10-22-netie-wiki-stage2.md` (PR #48, branch `claude/stage2-netie-wiki`) | netie-wiki stage 2; replay matches |
| 2026-10-22 | `2026-10-22-freeroute-core-stage2.md` (PR #47, branch `claude/stage2-freeroute-core`) | freeroute-core; parent go test run found 1 bad gate case, fixed in 8318d9a, re-run 17 of 17 and full suite green |
| 2026-10-05 | `2026-10-05-airgpt-stage2.md` | AirGPT (LibreChat) to stage 2: one endpoint, OpenVault /v1, memory off and labeled ungoverned, gate test red on baseline and green after, 0002 patch replays |
| 2026-10-05 | `2026-10-05-freeide-stage2.md` | freeide stage 2: OpenVault /v1 default provider, ids-only crew gate on shell/edit/webfetch, binary and config dir renamed; Zen free tier was a hidden vendor default; bun cannot reach GitHub tarballs here |
| 2026-10-05 | `2026-10-05-wave1-sessions.md` | Shape and reasons for the 3 stage 2 sessions |
| 2026-10-05 | `2026-10-05-ecosystem-lane.md` | 5 named projects are not forkable for sale; sibling patch gate is red on base; 4 tool bugs found only on real upstream trees |

## Earlier findings (2026-08-22, Pointer bootstrap lane, PR #3)

| When (UTC) | Agent | Keywords | Main idea |
|------------|-------|----------|-----------|
| 2026-08-22 13:41 | explore 3c0010a0 | windows-prove, POINTER_PROVE, install_windows | Highest-leverage: run prove + Desktop copy BEFORE daemon health throw. Prove does not need :7420. A wedged serve was the most likely reason no POINTER_PROVE.json appears. |
| 2026-08-22 13:24 | explore 74492c19 | cash-paths, PARKING_LOT, TAS-POINTER | Open: Agentic (31 Aug), YC late, Cradle, H1/Bugcrowd, Fiverr, forhire, Outlier. Closed: Slingshot, IPHatch, MDAG-AI. Product Pointer Electron HUD / Clicky / 60s recall still uncloneable. |
