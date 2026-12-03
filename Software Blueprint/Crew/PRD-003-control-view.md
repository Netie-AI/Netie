# PRD-003 - Netie Control, the view of the Cortex-Crew board

**Product:** Netie Control (plane 4), the board view of Cortex-Crew
**Owner:** founder
**Status:** draft (ticket NC-0). Describes what is already true. Adds no scope. Not applied until the founder merges a PR on `Netie-AI/Netie`.
**Repos in scope:** `Netie-AI/netie-control` (public). Planned home: `Netie-AI/Cortex-Crew`, "Control folds in" (NETIE.md section 7, repo table, line 270).
**Companion to:** PRD-002 operator factory (`Software Blueprint/Crew/PRD-002-operator-factory.md`).
**Created:** 2026-12-03 MYT

Citation keys used below:
- **N** = `Netie-AI/Netie` `NETIE.md` (version 1.1)
- **P2** = `Netie-AI/Netie` `Software Blueprint/Crew/PRD-002-operator-factory.md`
- **C** = `netie-control` `CLAUDE.md`
- **A** = `netie-control` `netie_control/app.py`
- **S** = `netie-control` `netie_control/sources.py`
- **T** = `netie-control` `tests/test_control_stays_plane_4.py` (other test files named in full)
- **PL** = `netie-control` `PARKING_LOT.md`
- **H** = `~/netie-lanes/nas-hosting/PLAN.md` (hosting plan, 3 Dec 2026, PLAN ONLY)

All line numbers are at `netie-control` main `93959c6` and the local `Netie` clone read on 2026-12-03.

---

## 1. Press release

### One page that says what is actually true in the estate

**Netie Control is the page the operator opens first. It shows whether Cortex, OpenVault and the Crew hosts answer, what the GitHub board holds, who is seated on which ticket, and which local CLI lanes exist. It does not run anything, hold any key, choose any route or decide any work.**

The estate already has an engine (Cortex), a vault and router (OpenVault) and an operator factory (Crew). What the operator lacked was one place that says, honestly, which of those is up right now and which could not be read. Control is that place. When a source cannot be read, the page says so and names the source. It never paints unknown as green.

Control is not a sibling product and not a second Cortex. NETIE.md says it plainly: "Netie Control is this board's view, not a sibling product" (N section 3, line 130), and "Crew is an app. Control is a view." (N section 6, line 225).

---

## 2. FAQ

### Internal

**Q: Is Control a product next to Crew?**
No. It is the view of the Cortex-Crew board (N line 130). The repo table says the planned Cortex-Crew repo is where "Control folds in" (N line 270). PRD-002 lists its repos as "planned `Netie-AI/Cortex-Crew` (or Control folded in)" (P2 line 6).

**Q: Why do four routes exist only to refuse?**
"A capability that is merely absent gets added back by the next person who needs it and does not know why it was left out" (C lines 19-22, A lines 11-14). A 405 that names the owner turns the decision into a test that can go red (A lines 72-75).

**Q: Can Control start Crew, Cortex or a desktop app?**
No. Launchers are declared, not executed (P-CTL-2, PL lines 25-38). Nothing in Control starts, restarts or kills the founder's desktop software (R-0015, C lines 56-58).

**Q: Will Control run on the NAS?**
The hosting plan lists it as a container (H section 2.1, line 119) and as phase P7 "Netie Control behind Access" (H section 4, line 334). Nothing is deployed. No image exists yet ("build and publish needed (no image PR yet)", H line 119).

---

## 3. What Control is

Each line is true in the code today, with its source.

| # | Is | Source |
|---|----|--------|
| IS-1 | A plane 4 operator shell that displays and launches | N section 2 table, line 34; C "What this is"; A lines 1-15; `/healthz` returns `plane: 4` (A lines 113-115) |
| IS-2 | The view of the Cortex-Crew board | N line 130, N line 225, N line 270 |
| IS-3 | Read-only health of Cortex (`NETIE_CORTEX_URL`, default `:8010`) | S `cortex_base` line 247, `cortex_view` line 332 |
| IS-4 | Read-only liveness and usage counts of OpenVault (`NETIE_OPENVAULT_URL`, default `:5000`), `priced=false` | S `openvault_base` line 251, `openvault_view` line 403; STATUS.md "OpenVault liveness" |
| IS-5 | Read-only view of Crew `:8020` (talk, belt, health) | S `crew_base` line 255, `crew_belt_view` line 487, `crew_talk_view` line 525, `crew_health_view` line 683; A `/v1/belt` lines 263-275 |
| IS-6 | Read-only health of the engine sidecar `:8023` and its plans, prompt ids and loopback fetch | S `sidecar_base` lines 326-328, `sidecar_view` line 574; A lines 428-465 |
| IS-7 | Estate gate verdict, shown verbatim, run fresh on request | S `estate_gate` lines 1881-1916; A `/v1/gate` lines 213-224 |
| IS-8 | GitHub board, CLAIMS fleet, pickup tray, ops poll, operator contract, invoke map | A lines 227-260, 278-289, 328-360, 400-413; C lines 31-44 |
| IS-9 | Launch links: Crew chat opens `:8020` in a new tab; Constructor sketch is served as files; local CLI lanes are listed with `executes: false` | A lines 306-325, 468-476; T `test_crew_chat_is_a_launch_not_an_iframe`, `test_launcher_lanes_are_declared_not_executed` |
| IS-10 | Public hourly board page on GitHub Pages | C line 41; `.github/workflows/board.yml`; `netie_control/publish_board.py` |

DMS: Control has no direct DMS health probe today. DMS appears only through the estate gate output (S line 1882) and a declared, not executed, launcher `dms-demo-verify` (S line 2348). See open question Q5.

---

## 4. What Control is not

| # | Is not | Route that refuses | Owner named in the 405 | Source |
|---|--------|--------------------|------------------------|--------|
| NOT-1 | A key vault | `/v1/secrets` | OpenVault | N section 3 line 75 ("exactly one key vault"); C line 26; A lines 77-81 |
| NOT-2 | A route picker | `/v1/route` | OpenVault FreeRoute | N section 3 lines 67-69; C line 27; A lines 82-86 |
| NOT-3 | A goal runner (decides work shape) | `/v1/goal` | Cortex | N section 6 line 224 ("A third orchestrator"); C line 28; A lines 87-91 |
| NOT-4 | A writer to any customer system | `/v1/run` | Cortex | N section 4 line 182 ("A write that does not pass an action type ... did not happen"); C line 29; A lines 92-96 |
| NOT-5 | A second Cortex | none, no engine code | n/a | N line 225; N lines 132-133 (no `dag_runner`, no ledger, no leave-machine gate) |
| NOT-6 | A starter or killer of desktop apps | none, enforced on launcher argv | n/a | C lines 56-58 (R-0015) |
| NOT-7 | A Crew composer or Crew UI copy | none | n/a | PL P-CTL-3 lines 40-52; T `test_no_paperclip_clone_and_no_crew_composer` |

Each 405 answers every verb (GET, POST, PUT, PATCH, DELETE) with `code: not_this_plane`, the owner and the reason (A lines 100-110, 492-504).

---

## 5. Out of scope

Everything below is already declined in the law or parked with an unlock condition. This PRD does not unpark any of it.

- Launcher execution (P-CTL-2, PL lines 25-38). Unlock: Control has a principal, or binds to loopback and says so.
- Crew converse inside Control (P-CTL-3, PL lines 40-52). Unlock: a NETIE.md section 3 amendment.
- Cortex refusal and manifest history beyond the activity window (P-CTL-1 remainder, PL lines 20-22). Unlock: Cortex ships the endpoint.
- Any new route, any write path, any key, any route choice, any work-shape decision.
- Anything in P2 section 3 (vendored Grok Bot, OpenWork `ee/`, a second ledger or vault).

---

## 6. Requirements and acceptance

Each requirement states its source. Each acceptance line maps to an existing test (file and name) or a **named future test** that does not exist yet. A future test is a proposal for an epic, not a claim of coverage.

### 6.1 Boundary (true today)

| ID | Requirement | Source | Acceptance | Test |
|----|-------------|--------|------------|------|
| R-1 | `/v1/secrets`, `/v1/route`, `/v1/goal`, `/v1/run` answer 405 with `code: not_this_plane`, a named owner and a reason longer than 40 characters | C lines 24-29; A lines 76-110 | GET on each path is 405 with owner and reason | T `test_a_forbidden_capability_answers_405_with_its_owner` |
| R-2 | The refusal holds for POST, PUT, PATCH, DELETE | A lines 498-504 | Each verb on each path is 405 | T `test_the_refusal_holds_for_every_verb` |
| R-3 | The forbidden set is exactly those four routes | C lines 24-29 | `set(FORBIDDEN)` equals the four paths | T `test_forbidden_set_is_exactly_the_four_405s` |
| R-4 | Control holds no key material, asserted on the source | C lines 51-52; N line 75 | No forbidden key name in any `netie_control/*.py` code line | T `test_control_holds_no_key_material` |
| R-5 | Display GETs stay GET and do not run anything | C hard rule 4; A docstrings lines 205-476 | POST to display paths is not 200; four 405s unchanged | T `test_display_gets_stay_get_and_do_not_run`, `test_v1_ops_is_display_only_poll_and_does_not_assign`, `test_v1_pickup_is_display_only_and_does_not_assign`, `test_v1_coordinate_is_display_only_and_does_not_invoke` |
| R-6 | Launchers are declared, never executed, and none targets the founder's desktop software | C lines 56-58; PL P-CTL-2 | `/v1/launchers` items all `executes: false`; no banned argv | T `test_launcher_lanes_are_declared_not_executed`, `test_no_launcher_touches_the_founders_desktop_software` |
| R-7 | Crew chat is a launch link, not an embed | PL P-CTL-3 lines 47-48 | Page has a `target="_blank"` link to Crew and no `<iframe>` or `<form>` | T `test_crew_chat_is_a_launch_not_an_iframe` |
| R-8 | OpenVault data is displayed, never a route choice or a price | C line 53; N section 3 lines 67-69 | Page does not claim a route choice; usage is counts with `priced=false` | T `test_openvault_up_does_not_claim_a_route_choice`, `test_openvault_usage_counts_are_display_not_a_price` |
| R-9 | Control probes loopback only and is not an open proxy | S lines 187-244 | Off-box URL returns an unread Reading naming "loopback" | T `test_loopback_probe_refuses_off_box_urls`, `test_v1_fetch_is_loopback_sidecar_not_an_open_proxy` |

### 6.2 Honest display (true today)

| ID | Requirement | Source | Acceptance | Test |
|----|-------------|--------|------------|------|
| R-10 | An unreachable source renders as a stated absence that names the source, never an empty panel | C hard rule 5 (lines 59-61, R-0011); S `Reading` lines 83-108 | Page shows "Could not read this source" and the reason | T `test_an_unreachable_source_is_stated_not_blanked`, `test_unreachable_crew_belt_is_stated`, `test_unreachable_crew_health_is_stated`, `test_unreachable_kb_is_stated`, `test_unreachable_fleet_and_pads_are_stated` |
| R-11 | Unknown never renders as green | C hard rule 5; N section 5 rule 6 (line 203) | Unread gate shows UNKNOWN, not PASSES; unread Cortex is never "up"; a Reading is live only with `ok` and `data.up` true | T `test_the_page_never_claims_a_pass_it_did_not_read`, `test_unreachable_cortex_never_renders_as_up`, `test_reading_live_does_not_invent_green`, `test_sidecar_up_does_not_green_crew_bind`, `test_v1_ops_unread_is_named_not_green` |
| R-12 | No invented data; a cached reading states its age | C hard rule 6; S `Reading.age_s` lines 96-99 | Shared reads report `age_s`; unread readings are not kept | `tests/test_shared_reads.py` `test_ttl_reuses_and_names_age_then_expires`, `test_unread_readings_are_not_kept`; `tests/test_ops_coalesce.py` `test_shared_routes_report_age_s` |
| R-13 | Displayed truth is not served stale by a browser or proxy | A `_NoStore` lines 512-535 | `/`, `/v1/*` and the 405s carry `Cache-Control: no-store` | `tests/test_http.py` `test_display_is_no_store`, `test_refusal_still_405` |
| R-14 | `/healthz` names product, plane and build | A lines 113-115 | `plane == 4`, `product == "netie-control"`, build imprint present or stated unimprinted | T `test_healthz_says_which_plane_it_is_on`; `tests/test_imprint.py` `test_unimprinted_is_stated_and_page_says_unknown` |
| R-15 | Read-only against the estate | C hard rule 7 ("`sources.py` writes nothing") | No write to any estate source | Covered indirectly by R-5. **Future test:** `test_sources_writes_nothing` (source scan of `sources.py` for file writes, subprocess writes and non-GET HTTP verbs) |

### 6.3 Hosting (from the NAS plan; NOT true today, no deploy implied)

These come from H, which is a PLAN ONLY document. None is met yet. They become epics only after the founder accepts this PRD and the NAS reaches P7 (H line 334).

| ID | Requirement | Source | Acceptance | Test |
|----|-------------|--------|------------|------|
| R-16 | Control ships as one container on the NAS, image built and published by CI, UID 1200 | H section 2.1 line 119; H line 20 (conventions) | Image exists with a pinned digest; runs as UID 1200 | **Future test:** `test_image_runs_as_uid_1200` (CI image job, extends the existing `wheel` job in `ci.yml`) |
| R-17 | Hard memory limit 256 MB, typical about 60 MB, P threads 0-3 | H section 3.1 line 157 | Compose sets `mem_limit: 256m` and `memswap_limit` equal; stays under budget in a basic load test (H gate 6, line 322) | **Future test:** `test_compose_sets_mem_limit_256m`; existing `tests/test_load.py` `test_forty_tabs_cost_one_board_fanout` is the in-process load basis |
| R-18 | Listens on port 8040 inside the container, no host port | H line 39; H section 1 rule 1 (line 76); C "Run it" | Compose has no `ports:` entry; container answers on 8040 | **Future test:** `test_compose_publishes_no_host_port` (mount and network lint, H line 285) |
| R-19 | HEALTHCHECK on `/healthz` | H section 3.6 line 253 | Dockerfile HEALTHCHECK targets `/healthz`; container reports healthy | **Future test:** `test_dockerfile_healthcheck_is_healthz` |
| R-20 | Behind Cloudflare Access at `work.netie.ai` (hostname TBD); the origin also checks the Access JWT | H section 1.1 lines 87 and 94; STATUS.md line 40 | Anonymous request is blocked at the edge | Manual edge check in H phase P2 style (line 329). No repo test can assert Cloudflare state. Cloudflare changes need the founder's GO. |
| R-21 | Env-only config: every peer URL and path comes from environment variables | H line 274 (delivery via env files); S lines 247-260, 322-328 (`NETIE_*_URL` already env) | No hard-coded Windows path is used when the env var is set. Today `NETIE_ROOT` (S lines 69-77), `NETIE_CONSTRUCTOR_DIR` (A lines 47-54) and the `LAUNCHERS` cwd and argv (S lines 2343-2349) still fall back to `D:\` or `E:\` paths | **Future test:** `test_container_config_is_env_only`. See open question Q6 for the launcher and gate paths. |
| R-22 | Unknown shows as unknown, never green, also when hosted | C hard rule 5; H section 4 gate 3 (line 319, "nothing keyed pretends to work") | Same as R-10 and R-11, run inside the container with peers down | Existing R-10 and R-11 tests; **future test:** `test_container_with_no_peers_renders_all_unread` |
| R-23 | Any public status feed carries no secrets and no internal hostnames | H section 3.7 line 273 ("No secret values ... in logs"); H line 94 ("Internal tools get no public hostname"); C hard rule 1 | The public board page and any status feed contain no `127.0.0.1`, no Tailscale or LAN address, no `*.ts.net`, and no secret-shaped string | Partial today: T `test_page_names_spaceship_host_to_reuse` (no `FTP_PASS`), `tests/test_shared_reads.py` `test_spaceship_host_view_has_no_password_on_fixture`. **Future test:** `test_public_board_page_has_no_internal_hostnames` |
| R-24 | Rolled out one service at a time through the G-svc gate: healthy 24 hours, kill test, reboot test, rollback to previous digest tested, mount lint | H section 4 lines 314-323 | Each gate recorded green in the status file the founder reads | Operational gates, not repo tests. Mount lint becomes **future test** `test_compose_mount_lint` (H line 285) |

---

## 7. Success assertion

> **WHEN** an operator opens Control and any source (Cortex, OpenVault, Crew `:8020`, sidecar `:8023`, the gate, the GitHub board) cannot be read, **THE SYSTEM SHALL** show that source as unread with its name and reason, never as green. **WHEN** anything calls `/v1/secrets`, `/v1/route`, `/v1/goal` or `/v1/run` with any verb, **THE SYSTEM SHALL** answer 405 naming OpenVault, OpenVault FreeRoute or Cortex. A Control change that adds a write path, a key, a route choice or a launcher that executes is a failing test, not a feature.

Today this assertion is covered by R-1 to R-14 tests above. Run: `python -m pytest tests/ -q` (C "Run it").

---

## 8. Open questions for the founder

Anything not grounded in N, P2, the code or H is here, not in the requirements.

| # | Question | Why it is open |
|---|----------|----------------|
| Q1 | **Placement.** Should this PRD live as `Software Blueprint/Crew/PRD-003-control-view.md` (a companion to PRD-002, matching N line 130 "this board's view") or in its own folder `Software Blueprint/Control/`? | N treats Control as part of Crew; the repo is separate today. Draft assumes the Crew folder. |
| Q2 | **Hostname.** Is `work.netie.ai` the final name? | H line 94 marks all hostnames TBD; DNS is not visible. STATUS.md line 40 asks for it. |
| Q3 | **Fold into Crew.** Does `netie-control` fold into the Cortex-Crew repo later, and when? | N line 270 says "planned; Control folds in"; P2 line 6 says "or Control folded in". The Cortex-Crew repo is not created. |
| Q4 | **Loopback probes in a container.** Control only probes loopback (S lines 187-244, R-9). On the NAS, Cortex, OpenVault and Crew are other containers or the agent VM, not loopback. Widen the allowlist to named Docker DNS peers via env, or keep Control on the box? | H section 1 puts Control on `app_net` beside its peers (line 63). Widening the probe is a code change and needs its own ticket and test. OpenVault placement is itself open (H section 3.4). |
| Q5 | **DMS health.** Should Control show DMS health directly (for example `/v1/ready`, H line 253)? | The ticket lists DMS; the code has no direct DMS probe, only the gate and a declared launcher. Adding one is new scope. |
| Q6 | **Gate and launchers off the laptop.** The estate gate is a subprocess on `D:\Netie` (PL P-CTL-4) and launchers name `D:\` paths. In a NAS container both will read as unread. Accept that, or wait for the gate as a library or service? | P-CTL-4 unlock is "the gate published as a library or a service". |
| Q7 | **Principal.** With Cloudflare Access in front, does Access count as the principal that unlocks P-CTL-2, or do launchers stay unwired? | PL lines 35-38. Recommendation: stay unwired; launchers on a NAS container would run on the NAS, not the operator's machine. |
| Q8 | **Public status feed.** Is the hourly GitHub Pages board (C line 41) the "status feed" the plan means, or is that the separate `status.netie.ai` Worker (H line 265)? | Both exist in plans; only the Pages board is built. |
| Q9 | **PRD format.** This draft follows PRD-002's shape. The Cortex and OpenVault PRD-001 files and Cortex `docs/PRODUCT_ROLES.md` could not be read in this session. Adjust headings to match PRD-001 if they differ. | Reading limits in the writer session. |

---

## 9. Feedback ledger

| # | Date | Raised in | Feedback | Routed to | Outcome |
|---|------|-----------|----------|-----------|---------|
| F1 | 2026-12-03 | Netie Lead for the founder | "treat Netie Control as Plane 4 per NETIE.md, and write its PRD as the first ticket" | this PRD (NC-0) | draft, awaits founder PR |
| F2 | 2026-12-03 15:20 MYT | Netie Lead for the founder | Placement: the PRD goes in `Netie-AI/Netie` (Crew folder kept as drafted, Q1). The board runs on the NAS. Read-only probes may reach the configured hosts (Q4: widen the probe allowlist to configured hosts, read-only, own ticket and test). Hostname: use an internal placeholder; the founder sets the public name (Q2). | Q1, Q2, Q4; section 6.3 | recorded here; requirement text not yet amended, follow-up tickets in `netie-control` |
