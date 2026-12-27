# Patches for sibling repos this token cannot push (403)

Apply on a machine with write access. Do not vendor OpenWork or Grok Bot.

Founder one-shot (measured sibling order, does **not** push):

```
python3 scripts/apply_product_patches.py --dry-run
python3 scripts/apply_product_patches.py --product pointer --repo /path/to/Pointer
python3 scripts/apply_product_patches.py --all --skip-tests
```

`--push` is refused. `--all` clones `SIBLING_PINS` (constructor `bfc7d3b`, OpenVault `3ba51cd`, Cortex `304bf84`, dms `ebe65cc`, Pointer `b42b98d`, control `93959c6`, KB `10356e5`), not live HEAD. Patches were re-cut on those pins on 2026-11-12; when a sibling moves, re-cut the lane and move its pin. Constructor extras `constructor-*-4896ddd.patch` stay out of `--all` (do not mix with the 3). OpenVault `crew-gate` lands before `crew-netie` (README's independent block is not apply order). Cortex never `uv add` Netie.git.

## Constructor (`Netie-AI/constructor`)

From the constructor repo root, on `landing-9-first-path` at `bfc7d3b`:

```
git apply docs/patches/constructor-core-strict-ir.patch
git apply docs/patches/constructor-engine-core.patch
git apply docs/patches/constructor-compiler-tests.patch
node --test tests/compiler.test.cjs
```

Re-cut 2 (2026-11-20) replaced the 26-patch all-or-nothing stack with 3. The compiler is the constructor repo's own `core/constructor.js`. Our checks are added there behind `compileIR(state, { strict: true })`, `topo(state, { strict: true })` and two new functions, `walkIR` and `cortexPayload`. Without `strict`, `compileIR`, `topo` and `ghostWalk` behave as at the pin. No second compiler lives in `engine.js`. No sibling-written test is edited, and the page keeps the sibling's load order (core, canvas, engine).

- `constructor-core-strict-ir.patch`: `core/constructor.js` only. Stands alone and changes nothing for the sibling's callers. Strict mode refuses an empty graph, unknown kinds, dangling edges, cycles, missing or duplicate ids, a disconnected graph, a fork with no app (`ambiguous output`), an unlabeled or unlisted `tool_call` action, and a note that carries `skill_body` / prompt / transcript / key text or runs over DitchContext 12k. It compiles only listed `object_type`, `data_point`, `data_type`, `action_type`, `fetch_from` and `tier` (an unlisted value is `null`, never invented: no `T0`, no `export_pptx`, no `inventory`). The entry is the Kahn source, the output is the Kahn sink app (or the one sink), notes never ride into the IR, `export_pptx` / `item.intake` / `amend.apply` / `call_action` set `requires_confirm` and `agent.checked` stays an event. It also exports `rankForKinds`, `listedOrEmpty`, `listedOptions`, `objectForSetPoint`, `applyObjectType`, `nodesWithoutNotes`, `walkIR` and `cortexPayload`.
- `constructor-engine-core.patch`: needs the first. `engine.js` calls the strict compiler with the canvas catalog (`canvasState`), ghost / run / fetch / recommend POST `cortexPayload` (compiled IR in Kahn order; a refused graph does not leave the machine), `set point` does not invent `inventory`, and `bindWhenReady` lets the file load in Node. `app.js` adds `amend.apply` / `call_action` to the action list and its pickers show `(pick)` instead of inventing the first object, point, action or tier.
- `constructor-compiler-tests.patch`: needs both. Adds `tests/compiler.test.cjs` and a compiler step in `.github/workflows/test.yml`.

Measured 2026-11-20 on fresh clones of `landing-9-first-path` at `bfc7d3b`, unpatched and patched: `node --test tests/compiler.test.cjs` 62 passed; `node --test tests/*.test.js tests/unit/*.test.js` 118 passed, 0 failed both ways, same test names; `node scripts/check-laws.js` passes both ways; the Playwright suite (`tests/e2e`, 52 tests) 52 passed both ways. The patched tree changes 5 files (`.github/workflows/test.yml`, `app.js`, `core/constructor.js`, `engine.js`, new `tests/compiler.test.cjs`) and none of the 20 files the constructor repo wrote under `tests/`. Playwright ran as the preinstalled 1.63.0 runner, not the repo's pinned 1.56.1. The compiled-IR POST is not verified against a Cortex mount.

**Open decision (founder):** strict is opt-in, not the default. The constructor repo's `tests/constructor.test.js` pins `compileIR(state).nodes[app].action_type === "emit"`, and its own `fdeSample()` sets it. Strict mode drops an unlisted action on a non-tool node (the gate's `unlisted action_type on a non-tool node is dropped` asserts that exact input). Both cannot be the default without editing one of the two tests, so the memo is in `docs/subagents_findings/2026-11-20-recut2-constructor.md` (D1).

Optional thinner stack (do **not** mix with the 3): `constructor-ir-4896ddd.patch` then `constructor-inspect-4896ddd.patch`. Portable Python IR is `scripts/constructor_ir.py` (`from netie.route import compile_ir`).

## OpenVault (`Netie-AI/OpenVault`)

From the OpenVault repo root, on `main`:

```
git apply docs/patches/openvault-detect-stacks.patch
cd OpenMW && uv run pytest tests/test_detect_stacks.py tests/test_detect_stacks_tmp_path.py -q
```

No patch in this stack edits a test file OpenVault wrote (rule 1 of `DR-PROPOSED-parked-patches-yield-to-sibling-tests.md`). Tests the patches add live in new files: `test_detect_stacks_tmp_path.py`, `test_route_strategies_netie.py`, `test_freeroute_metering_strip.py` (the commands below name both the sibling file and ours). The gate asserts the stack only adds files under any `tests/` dir.

Also, in this order (lkgp edits StrategyName after strict-random):

```
git apply docs/patches/openvault-strict-random.patch
git apply docs/patches/openvault-lkgp.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py -q
```

Adds `strict-random` (9th) then `lkgp` (10th of 19 OmniRoute user-facing strategies). LKGP stickies the last *successful* `execution_key` and clears that pin on a later failure of the same key. Not OmniRoute SQLite provider+connection.

Then:

```
git apply docs/patches/openvault-context-headroom.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py -q
```

Adds `context-optimized` (11th: largest known `context_window` first; no model catalog) and `headroom` (12th: `1 - max(util_5h, util_7d)`; missing util = full headroom; no provider quota fetch).

Then:

```
git apply docs/patches/openvault-reset-window.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py -q
```

Adds `reset-window` (13th: soonest `reset_remaining_ms` first; unknown last; no quota fetch; tie-band rotation not ported).

Then:

```
git apply docs/patches/openvault-reset-aware.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py -q
```

Adds `reset-aware` (14th: session/weekly remaining mixed with reset-pressure; missing reset remaining => urgency 0, remaining-only; OmniRoute uses 0.5 there; `limit_reached` last).

Then:

```
git apply docs/patches/openvault-cache-optimized.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py -q
```

Adds `cache-optimized` (15th: SHA-256 rendezvous of caller `cache_key` onto connection/execution identity; empty key leaves order; no prefix analyzer, no OAuth occupancy). Measured on this VM 2026-08-27: 22 passed. Push 403.

Then:

```
git apply docs/patches/openvault-execution-shapes.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py -q
```

Adds the last 4 OmniRoute *names* as execution shapes, not sorts: `fusion` (panel + judge), `pipeline` (sequential thread), `context-relay` (first available + warning-band handoff), `auto` (must resolve to a sort). `apply_strategy` raises `StrategyNotASort`. PUT `/api/route/strategy` returns 400. Chat `/v1` is not wired to `run_fusion`. No autoCombo engine, no Codex quota fetch, no quorum-grace timers. Measured 2026-08-27: 35 passed. Push 403.

Then:

```
git apply docs/patches/openvault-chat-dispatch.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

`dispatch_combo` runs the 4 shapes. `/v1` fail-closes (`openvault_execution_shape`) so `model: fusion` is 400, not a key walk. `model: auto` stays the catalog alias (empty pool still 503). Measured 2026-08-27: 43 passed. Push 403.

Then:

```
git apply docs/patches/openvault-hop-walk.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

Hop-walk `call_model`: first healthy hop that can serve the panel model, sequential httpx.Client posts. `combo.models` present -> dispatch. Missing models still 400. Streaming shapes still 400. No quorum-grace, no breaker park on this path. Measured 2026-08-27: 47 passed. Push 403.

Then:

```
git apply docs/patches/openvault-hop-failover.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

Empty first hop falls through to the next hop that can serve the model. Pipeline `/v1` threads step output. Still sequential, not parallel quorum-grace. Measured 2026-08-27: 50 passed. Push 403.

Then:

```
git apply docs/patches/openvault-hop-park.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

Execution-shape posts use the same `classify_attempt` / `_apply_outcome` as the key walk: 429 parks, 5xx trips, 401 quarantines, 422 kills the job, OPEN breaker skips the post. Empty dispatch is 503, not a fake 200. Measured 2026-08-27: 53 passed. Push 403.

Then:

```
git apply docs/patches/openvault-hop-stream.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

Last hop may SSE (panel and intermediate pipeline steps stay buffered). Nameless `model: fusion` with `stream: true` is still 400. 500 on the stream hop falls through. One-survivor skip wraps buffered text as SSE (no second call). Not OmniRoute parallel quorum-grace. Measured 2026-08-27: 57 passed. Push 403.

Then:

```
git apply docs/patches/openvault-hop-relay.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

`/v1` context-relay reads caller `combo.available` and `combo.handoff` (or `contextHandoff`). Skip unavailable; inject the handoff blob; all-unavailable is 503. No Codex quota fetch. Not OmniRoute SQLite contextHandoffs. Measured 2026-08-27: 62 passed. Push 403.

Then:

```
git apply docs/patches/openvault-hop-trace.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

Usage ledger names the last successful hop (`vault_key_id` / provider / model_served), not `provider=dispatch`. Panel members before the judge are not each a ledger row (one request, one row). Measured 2026-08-27: 64 passed. Push 403.

Then:

```
git apply docs/patches/openvault-hop-usage.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

Last-hop upstream `usage` is copied onto the dispatch JSON so the ledger is measured, not a reservation. Panel tokens are not summed. No usage on the last hop stays estimated. Measured 2026-08-27: 65 passed. Push 403.

Then:

```
git apply docs/patches/openvault-hop-persist.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

`/v1` context-relay remembers a caller-supplied handoff blob in process memory so the next request can omit the blob (`combo.sessionId`). Caller blob wins over the store. No Codex quota fetch. No generated summary. Not OmniRoute SQLite. Measured 2026-08-27: 68 passed. Push 403.

Then:

```
git apply docs/patches/openvault-hop-anthropic.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

Execution-shape hop-walk skips Anthropic hops (same as the key walk). If they were the only matches, `/v1` returns 503 `anthropic chat not via /v1 proxy yet` and does not post. Not a Messages API. Measured 2026-08-27: 70 passed. Push 403.

Then:

```
git apply docs/patches/openvault-hop-scope.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

In-process handoff store is keyed by issued-seat identity (`tenant`) plus session. Same `sessionId` on another seat does not inject. Empty tenant does not persist. Not OmniRoute SQLite. Measured 2026-08-27: 72 passed. Push 403.

Then:

```
git apply docs/patches/openvault-hop-serve.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

No matching hop raises 503 `no hop can serve model` instead of empty-dispatch. Not a fake 200. Measured 2026-08-27: 73 passed. Push 403.

Then:

```
git apply docs/patches/openvault-hop-bound.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

In-process handoff store keeps at most 32 blobs per issued seat; oldest session is evicted. Other seats are untouched. Not OmniRoute SQLite. Measured 2026-08-27: 74 passed. Push 403.

Then:

```
git apply docs/patches/openvault-hop-catalog.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

Execution-shape `serves()` is catalog membership, not `resolve_model` first-choice rewrite. Garbage ids and other-provider ids are 503 `no hop can serve model`. Empty catalog (anthropic) still owns a concrete id so the named skip can fire. Key walk is unchanged. Measured 2026-08-27: 77 passed. Push 403.

Then:

```
git apply docs/patches/openvault-quota-share.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py -q
```

`combo.strategy: quota-share` (and PUT `/api/route/strategy`) is 501 `openvault_unported`, not unknown 400 and not a key walk. Body flags `parallel` / `quorumGrace` / `fetchQuota` / `persist: sqlite` / `autoCombo` / `compress` / `mcp` / `a2a` are the same 501, not a silent sequential walk. OmniRoute-internal quota-share is not a 16th sort. Measured 2026-08-28: 86 passed. Push 403.

Then:

```
git apply docs/patches/openvault-hop-strip.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py tests/test_freeroute_metering.py tests/test_freeroute_metering_strip.py -q
```

Upstream hop posts drop `combo` / `skill_body` / `transcript` / OmniRoute flags. `/v1` with `skill_body` (or combo.transcript) is 400 `openvault_crew_body`, not a key walk. Measured 2026-08-28: routing+chat **90 passed**. Push 403.

Then:

```
git apply docs/patches/openvault-hop-sidecar.patch
cd OpenMW && uv run pytest tests/test_route_strategies.py tests/test_route_strategies_netie.py tests/test_execution_shapes.py tests/test_execution_chat.py tests/test_freeroute_acceptance.py tests/test_freeroute_metering.py tests/test_freeroute_metering_strip.py -q
```

`metadata` / `extra` sidecar bags with `skill_body` / `transcript` / `instructions` are 400 `openvault_crew_body`. Hop posts strip those keys from sidecar dicts. Chat `messages` text may still say the word `skill_body`. Do not recurse into `tools` (a schema may name `instructions`). Measured 2026-08-28: routing+chat+crew-gate **145 passed**. Push 403.

Then:

```
git apply docs/patches/openvault-ship-netie.patch
cd OpenMW && uv add git+https://github.com/Netie-AI/Netie.git
uv run pytest tests/test_ship_netie_claim.py -q
```

Live deploys call `claim_deploy`, which uses `from netie.route import report_deploy` when Netie is installed. Constructed URLs refuse. Simulated is not HT1. Without Netie the same rule runs locally so OpenVault CI does not hard-fail. `classify_deployment` still names simulated; this gate only runs when the engine is about to label a deploy live. Follow-on `openvault-ship-claim-ov.patch` forwards `ov=` through that claim. Score stays **2/10** (HT1 not done). Push 403.

Then:

```
git apply docs/patches/openvault-crew-netie.patch
cd OpenMW && uv add git+https://github.com/Netie-AI/Netie.git
uv run pytest tests/test_crew_gate.py tests/test_crew_netie_gate.py -q
```

OpenVault's own `POST /api/crew/gate` calls `check_crew_gate` before its resolver. `check_crew_gate` uses `from netie.crew import refuse_crew_gate` when Netie is installed. Skill bodies and kinds Netie does not know (`skill` without ids, `mcp`) refuse. A refusal lowers `allowed` and goes first in `reasons`; OpenVault's signpost (`found`, `owner`, `location`) and the audit echo stay. `kind=skill` passes the check only when the POST carries ids-only `skill_ids` that include that id (`openvault-crew-skill-ids.patch`); OpenVault's registry still decides after that. Without Netie the same rule runs locally. Vault lookup stays in OpenVault. Wrap score stays **3/10**. Push 403.

Then:

```
git apply docs/patches/openvault-crew-skill-ids.patch
cd OpenMW && uv add git+https://github.com/Netie-AI/Netie.git
uv run pytest tests/test_crew_netie_gate.py -q
```

Then:

```
git apply docs/patches/openvault-free-pool.patch
git apply docs/patches/openvault-free-pool-route.patch
cd OpenMW && uv add git+https://github.com/Netie-AI/Netie.git
uv run pytest tests/test_free_pool.py tests/test_free_pool_route.py -q
```

`POST /api/route/free` picks FREE-tier hops (`from netie.route import assist_free_pool` when Netie is installed; same rule locally otherwise). Empty free pool is 503 with register-url help, never an invented key. Catalog must not carry `api_key`. Quota fetch / autoCombo / parallel stay 501. Not a 16th sort. Score stays **4/10** gateway. Push 403.

Then:

```
git apply docs/patches/openvault-ship-claim-ov.patch
cd OpenMW && uv add git+https://github.com/Netie-AI/Netie.git
uv run pytest tests/test_ship_netie_claim.py -q
```

`claim_deploy(ov=)` forwards to `report_deploy` which POSTs `/api/crew/gate` with skill ids. The live engine label and `/api/ship/engine` pass that gate when `parent_run_id` is on the body (`bind_claim_ov`; in-process crew post, no HTTP loopback). Without run ids the claim still parses and does not POST. Simulated is not HT1. Score stays **2/10**. Push 403.

Independent of routing:

```
git apply docs/patches/openvault-crew-gate.patch
cd OpenMW && uv run pytest tests/test_crew_gate.py tests/test_contract.py -q
```

Re-cut 2026-11-20. OpenVault PR #44 is on the pin and owns `POST /api/crew/gate`. This patch no longer registers a second route (the old cut shadowed #44 and turned 2 of OpenVault's own tests red). It edits the one route, tighten only:

- A request that carries `skill_body` / `prompt` / `instructions` / `transcript` is `allowed: false` (#44 dropped the field and answered as if it was not sent).
- `kind=skill` and `kind=mcp` keep #44's signpost (`found`, `owner`, `location`) but are `allowed: false` (#44 says `allowed: true` for both Netie-KB rows). Open decision, see `docs/subagents_findings/2026-11-20-recut2-openvault.md`.
- Every other kind gets the resolver verdict unchanged. Unknown kind or intent stays #44's 422.

No OpenVault test is edited: the old `tests/test_contract.py` hunk is gone (the pin already lists the route). Measured 2026-11-20 on pin `3ba51cd`: `tests/test_crew_gate.py` 7 passed after this patch; full OpenMW suite with all 32 patches in the finding.

## Cortex (`Netie-AI/Cortex`)

Do not `uv add git+https://github.com/Netie-AI/Netie.git`. Cortex already owns the Python package name `netie` (CortexOS alias). From the Cortex repo root, on `main` (`304bf84`):

```
git apply docs/patches/cortex-netie-path.patch
git apply docs/patches/cortex-web-via-runner.patch
git apply docs/patches/cortex-role-execute.patch
git apply docs/patches/cortex-observe-guard.patch
python3 -m pytest tests/dms/test_constitution_path.py tests/dms/test_broker_no_skip.py tests/dms/test_f7_rbac.py -k "not tool_runner" -q
```

Copies `scripts/cortex_path.py` to `CortexOS/constitution/cortex_path.py`. `/dms/query` post-checks a bound VerifiedManifest before a non-abstain answer (unbound still abstains, not 400). `tool_runner` refuses coding-agent tools (`bash` / filesystem) before the ontology allowlist. `/a2a/messages` calls `run_question(..., pack=dms, a2a=True)`. `default_broker` no longer skips F8 for `web_search` / `web_fetch` / `find_*`: every broker call is one `run_tool_call`. `web_fetch` is a runner built-in (`AGENT_BUILTINS`) that only the broker opts into (`agent_builtins=True`): the runner forces Cortex's `public_only` guard whatever the model passes, ledgers `action.tool_call` or `action.tool_call_denied` (verdict `public_only`), and returns Cortex's own fetch result, so Cortex's `tests/harness/test_hx01_quick_fixes.py` passes unchanged (founder ruling 2026-11-20: both). `web_search` and `find_*` have no runner handler and still deny as unregistered. `/dms/actions/web_fetch` and DAG tool nodes still deny; the C2 allowlist does not grow. Then `cortex-role-execute.patch` puts `require_role` on the `dms_query.py` write routes (`propose-edit`, `analyse-entry`, `add-entry`: steward, engine auth port) and on `chat_routes` (TAS-CORTEX named gap). `/dms/query` itself stays keyless (founder ruling 2026-11-20); the patch's `test_dms_query_stays_keyless` asserts it. `app_routes` and `dag_run` are already gated on Cortex HEAD (TRUST-01, `require_spend_key`), so the patch no longer touches them. **Open decision:** the `chat_routes` gate passes Cortex's own `tests/dms/test_f2_chat.py::test_chat_api_routes` only because the patch adds a key header to that test (3 lines); unedited, that test gets 401. Memo and suite counts: `docs/subagents_findings/2026-11-20-recut2-cortex.md`. Then `cortex-observe-guard.patch` sends `computer.observe` / screenshot names through `guard_observe` (uncropped PNG / clipboard / window dump refuse). Portable Netie `run_question` also requires `role` on write/tool and calls `guard_observe` for observe tools. Score stays **4/10** governed Q&A. Pointer governed score stays **2/10** until this lands on Cortex HEAD. Push 403.

## DMS (`Netie-AI/dms`)

dms package name is `dms`, so `uv add git+https://github.com/Netie-AI/Netie.git` is the intended caller. From the dms repo root, on `main` (`ebe65cc`), apply in this order (the second also applies alone on the pin):

```
git apply docs/patches/dms-netie-acl.patch
git apply docs/patches/dms-demo-acl-resolve.patch
uv add git+https://github.com/Netie-AI/Netie.git
pytest tests/test_netie_acl.py tests/test_netie_acl_paths.py tests/test_space_acl_boundary.py tests/test_live_ask.py -q
ruff check apps packages tests
mypy apps/api/dms_api packages/core/dms_core packages/cortex_client/cortex_client packages/executor/dms_executor packages/ledger/dms_ledger
```

Re-cut 2 (2026-11-20, finding `docs/subagents_findings/2026-11-20-recut2-dms.md`). The first cut gated one of nine answer paths (six lanes of `live_ask`, user SQL, a confirmed held SQL, the demo ask). Now every executor path that returns source rows goes through one entry, `dms_executor.netie_acl.guard_envelope`, which calls `guard_live_answer` and so `answer_or_abstain` (from `netie.dms` when installed; the same rule locally otherwise):

- `Executor.live_ask`: one call at the exit, beside dms's own `refuse_ungranted_answer`. That covers all six lanes (follow-up, verified query, pack, bronze sheet, generative, contract ask).
- `Executor.answer_user_sql`, `Executor._run_held_sql` (the Yes of a reconfirm; the Space's grants are re-read at Yes time, not taken from the stored token) and `Executor.demo_ask` (only when a `space_id` is given).
- Warehouse and bronze preview with `space_id` call `browse_or_abstain` (unchanged from the first cut).

A refusal is an envelope with `abstained: true`, `abstain_reason: space_acl`, `rows: []`; its text names no table. The statement is read through dms's own parsers (DuckDB's parse and the audit parser, unioned) and restated as the relations it reads before the gate sees it, so a quoted name, a default schema, `TABLE t`, Cortex's `warehouse_<table>` lake alias and `bronze.<t>` for a bare upload grant `<t>` are read as the table they are (granted stands, ungranted abstains; `hr.<t>` or another upload do not). SQL that reads no relation, a table function, or an unparseable statement abstains. Without a Space, personal/company-default mint is unchanged.

The series adds `tests/test_netie_acl.py` and `tests/test_netie_acl_paths.py` and edits no test the sibling wrote (the gate in `scripts/test_sibling_patches.py` asserts that). What the dms suite showed, base and patched, is in the finding. One behaviour is open for the founder: a Space-scoped answer whose rows serialize past 12000 characters abstains (`answer_or_abstain` DitchContext), now on every path. To run the whole dms suite on a patched clone, commit the applied patches in that clone first (locally, never pushed): the grade52 tests refuse an uncommitted `apps/` or `packages/`. Score stays **3/10**. Push 403.

`dms-demo-acl-resolve.patch`: `demo_acl` returns `resolve_session_acl` (SourceGrant rows) instead of `row_predicates={t: "TRUE"}`. Portable `from netie.dms import mint_object`. Unchanged in re-cut 2; it applies alone on the pin and after the first patch.

## Pointer (`Netie-AI/Pointer`)

`uv add git+https://github.com/Netie-AI/Netie.git` then `from netie.pointer import bind_computer, invoke_hand, guard_observe`. From the Pointer repo root, on `main` (`b42b98d`):

```
git apply docs/patches/pointer-netie-hands.patch
git apply docs/patches/pointer-observe-guard.patch
node test/netie-hands.test.js
node test/netie-observe.test.js
node test/uacc.test.js
```

UACC catalog still *names* planner / clipboard / list_windows (DR-0005). Search and `computer.status` skills drop them as executable hits. `bindComputer` refuses e2b / Perplexity Computer. Native `computer.observe` stays Pointer's own API (uncropped PNG / clipboard / window list; `uacc.test.js` still **16 passed**). Additive `governed: true` / `guard_observe` needs Cortex allow and refuses uncropped PNG / clipboard / window dump. Portable `from netie.pointer import guard_observe`. Portable `bind_pointer_skill` maps HEAD's 15 catalog ids onto that wrap (`windows-mcp` is local). Score stays **3/10** tray, **2/10** governed until Cortex HEAD calls the guard. Push 403.

## Control (`Netie-AI/netie-control`)

`uv add git+https://github.com/Netie-AI/Netie.git` then `from netie.control import project_board, project_session, MAX_BOARD_CHARS, board_index`. From the netie-control repo root, on `main` (`93959c6`):

```
git apply docs/patches/control-netie-board.patch
pytest tests/test_netie_board.py tests/test_control_stays_plane_4.py -q
```

`sources.board` runs gh issues through `fit_issue_board` and then `guard_issue_board` (`from netie.control import project_board` when installed; same refuse locally otherwise). Local fallback also projects `crew_index["skills"]` as id/source cards, exposes `board_index` (graph runs + Factory tickets + skill ids), and `project_session` lists skill ids. `/v1/rdp` `/v1/vnc` `/v1/guacamole` `/v1/ssh` answer 405 (in `NOT_GUACAMOLE`, not `FORBIDDEN`, which stays the four write paths). Score stays **1/10** Guacamole, **2/10** board. Push 403.

Past the board budget (`MAX_BOARD_CHARS` 12000, unchanged) the board no longer goes dark. `fit_issue_board` keeps the leading open-issue rows that fit, in gh search order, and counts every other row: `fetched == shown + omitted + withheld`. `omitted` is the rows past the first one that did not fit. `withheld` is a row whose text names a guarded key (`prompt`, `transcript`, `password`, `skill_body`, the vault key name): it is never displayed, only counted. Both counts print on the board, in the server body, the public Pages board and the page script (`Left out: 58 of 100 open issues did not fit the 12000 character board budget. The first 42 in search order are shown.`), next to the sibling's own `Truncated:` line, and `truncated` is raised so pickup sees it. A guarded key as a row key, or a remote-desktop kind, still refuses the whole board, and an unreachable gh still reads unreachable. `guard_issue_board` itself is unchanged and still refuses an unfitted over-budget list. The patch's `ControlDenied` is the contract's class when Netie is installed, so one `except` catches both.

Measured on this VM 2026-11-20 on `93959c6` (fresh clones, `fastapi` 0.165.0, `pytest` 9.2.0, Python 3.13): sibling suite **173 passed** unpatched, **194 passed** patched (no failure, 21 added tests), 194 with `netie.control` importable. The two files above: 149 passed. `ruff check netie_control tests` (the sibling CI lint, ruff 0.16.8): clean patched, as on base. Real rows: the org's newest 100 open issues (of 307 visible to this session) show 42 and count 58 left out. **Not covered:** the `completed`, `prs` and `actions` slices are not budgeted or row-guarded, as before. Not run: a live `gh` on an operator machine, and a browser. See `docs/subagents_findings/2026-11-20-recut2-control.md`.

## Netie-KB (`Netie-AI/Netie-KB`)

`uv add git+https://github.com/Netie-AI/Netie.git` then `from netie.kb import show_brief, lookup, list_briefs`. From the Netie-KB repo root, on `main` (`10356e5`):

```
git apply docs/patches/kb-netie-index.patch
python3 tests/test_netie_index.py
```

`kb_show` / GET `/item/S-*` return an index row (id, title, status), never the skill markdown body. GET `/index?kind=skill` and MCP `kb_list(kind=skill)` return JSON briefs (`list_briefs` when Netie is installed; `_brief` locally). Rules / workflows / findings / attacks still dump corpus text on show. `child_text` uses `from netie.kb import show_brief` when Netie is installed; same rule locally otherwise. Crew `register_index(list_briefs(rows))` is the dump path. Wrap score stays **3/10**. Push 403.


## Voice capture (personal tool, not a Netie product)

Founder's personal capture tool. It is **not** in `NETIE.md`, not in `ecosystem/catalog.json`
and claims no stage. It calls Anthropic or Gemini with its own key, so it is **off** the safe
path (app -> Cortex -> OpenVault). Making it a product needs a PRD and an OpenVault route
first. The patches are parked here only because this token cannot push anywhere else.

Upstream: `https://github.com/shdennlin/whisper-wrap` at `56e5cf6` (MIT, class A). The
upstream `LICENSE` is untouched by every patch in the series.

```
git clone https://github.com/shdennlin/whisper-wrap && cd whisper-wrap
git checkout 56e5cf60bc358a88b66b09909cefcab4fe211908
git am /path/to/Netie/docs/patches/voice-capture-000*.patch    # 0001 to 0005
uv sync --extra dev && PATH=$PWD/.venv/bin:$PATH bash scripts/model-manager.sh download breeze-asr-25
uv run pytest tests/test_capture.py tests/test_capture_view.py tests/test_llm_claude.py
```

`0001` adds `POST /capture`: iPhone Shortcut audio -> Whisper -> model -> `tasks.md`,
`notes.md`, `expenses.csv` under `DATA_DIR/capture/`. Bearer token required, the endpoint
refuses when `CAPTURE_TOKEN` is unset. A sort failure keeps the transcript in `inbox.md` and
the response says `sorted: false`. `0002` lets `POST /ask` answer with Claude. `0003` adds a
phone page (`/capture/ui`), an item list and task tick-off, sorting on Gemini's free tier when
no Claude key is set, validation of every field the model returns, and `evals/` (59 cases and
a scorer). Setup and the Shortcut steps are in the patched tree at `docs/CAPTURE.md`.

`0004` adds `evals/audio/`: the 59 cases turned into speech, run through Whisper, then through
the same sorter, with word error rate and a results file per model, plus runner tests with the
network stubbed. It also fixes the `large-v3-turbo` registry entry (see below). `0005` makes the
tool run under Docker: CPU-only torch image, a data volume, a `/status` healthcheck, the capture
variables passed through, a first-start model fetch, and `docs/CAPTURE-DOCKER.md` in the patched
tree. `0005` applies without `0004`; the order matters only for the numbering.

Measured 2026-11-12, with upstream installed in the session:

- The three patches apply with `git am` on a pristine `56e5cf6`; there, the three capture test
  files give 76 passed.
- Whole suite on the patched tree: 605 passed, 9 failed. Pristine `56e5cf6`: 528 passed, 10
  failed, the same meeting-mode, model-download and status tests (extras not installed).
- Live server, real audio: two spoken recordings (text-to-speech, not a human voice) posted the
  way the Shortcut posts them came back sorted in about 16 s each on CPU, the files were
  written, the item list and tick-off worked, and the page was driven in a headless browser at
  phone width. No token and a wrong token both got 401.
- Sorting accuracy on `gemini-3.1-flash-lite`: 57 of 59 eval cases.

Not run: sorting on Claude (no key in the session), the Shortcut on a real phone, a human
voice, Docker (compose is not set up for capture; the doc says so, and `0005` changes that). The model registry's
`large-v3-turbo` entry points at a Hugging Face repo that returned "not found"; use the
default `breeze-asr-25`. See `docs/subagents_findings/2026-11-12-voice-capture.md`.

Measured 2026-11-20 (`0004`), 59 clips from one synthetic English voice (gTTS), CPU only, sorter
`gemini-3.1-flash-lite`, one run unless stated:

| Speech model | WER raw / numbers folded | End to end correct (run 1 / run 2) | s per clip | Server memory after load |
|---|---|---|---|---|
| `breeze-asr-25` (default) | 14.0% / 10.6% | 53 of 59 / 54 of 59 | 12.0 | 2.4 GB |
| `large-v3-turbo` | 10.7% / 7.5% | 49 of 59 / 50 of 59 | 15.6 | 4.0 GB |

Clean text on the same sorter scored 57 of 59. The default stays `breeze-asr-25`: turbo hears
English better but filed 4 fewer cases right in both runs. At the default compute type it also
ran 30% slower and held 1.6 GB more; with `COMPUTE_TYPE=int8` it is faster (10.2 s) and lighter
than breeze on this CPU, worth a trial on real recordings.
Three of breeze's four losses against clean text are Malay words mis-heard by Whisper. The
fixed `large-v3-turbo` entry points at `dropbox-dash/faster-whisper-large-v3-turbo` (the repo
faster-whisper's own alias now redirects to); `Systran/faster-whisper-large-v3-turbo` answers
401. Limits: n = 59, cases written by a model, one synthetic voice, Malay words read by an
English voice; numbers and limits in the patched tree's `evals/audio/README.md`. Finding:
`docs/subagents_findings/2026-11-20-voice-capture-track.md`.

Measured 2026-11-20 for `0005` (Linux, Docker Engine 29, 4-core CPU, no GPU; the sandbox needed its
own CA lines in the build, not part of the patch): cold build 130 s, image 5.47 GB (15.2 GB with
the lockfile's CUDA wheels), healthy in about 20 s, 1.8 GiB idle. No token and a wrong token 401,
empty `CAPTURE_TOKEN` 503. A text and an audio capture were sorted and written to the data
volume; `down`/`up` and `up --build` after a code edit kept them; `CAPTURE_TZ=Asia/Kuala_Lumpur`
wrote `+08:00`; backup with `docker compose cp` worked both ways. A fresh clone at `56e5cf6` took
`git am` of `0001` to `0005` (second agent), capture tests 76 passed, `evals` 46 passed. Not
run: Windows or Docker Desktop, a phone, the original Dockerfile, a GPU image. `docs/CAPTURE.md`
still says Docker is not set up; the replacement text is in the finding.
