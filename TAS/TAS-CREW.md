# TAS-CREW - Cortex-Crew technical architecture

**Plane:** 4 (application - operator factory) · **Repo:** not created · **PLANNED**
**Measured:** 2026-08-27 against public references and the Netie constitution, not against a Crew codebase. There is no `Netie-AI/Cortex-Crew` (or `cortex-crew`) visible to this estate token. Treat every section below as planned unless a later TAS revision is measured against code.

> **Out of date (2026-12-27).** Crew now exists: code in `Cortex/CortexOS/crew`, running in preview, and its company door is sold in the bundle (`NETIE.md` s3, DR-0006 proposed). This page describes the plan of August and needs measuring again.

Companion: `White Paper - Why/WP-001-accountable-ai-operating-system.md`, `docs/decisions/DR-0001-one-decision-layer.md`.

---

## 1. What it is

The operator factory: a plane-4 app that *hosts* Cortex for the people who run the estate. It staffs role-agents, projects GitHub Issues onto a live board, loads skills from Netie-KB, keeps ticket runners alive, and (later) offers shared live sessions a team can drop into.

**It is not a second Cortex.** It has no `dag_runner`, no manifest enforcer, no ledger, no leave-machine gate. Those stay in Cortex and OpenVault. Crew sends work in and renders what comes back.

**It is not Netie Control as a sibling product.** Control (reported: 12 files, 1 commit, deliberately thin - estate gate, ledger/manifest/refusal views, board) is the board *view* of Crew. Fold it in on day one. Do not stand up a fourth shell.

**It is not AirGPT.** AirGPT is the customer host shell. Crew is internal first; multiplayer customer sessions are a later AirGPT surface over Crew, not a merge of the two apps.

**First artefact (in Netie, until the Crew repo exists):** public import `from netie.crew import bind_deep_agent, crew_harness_profile, TokenBudget` (`uv add git+https://github.com/Netie-AI/Netie.git`). Wrap (empty wrap and extra unwrapped names refuse; Deep Agents builtins `ls` / `read_file` / `write_file` / `edit_file` / `delete` / `glob` / `grep` / `execute` / `task` / `write_todos` refuse even if a gate would allow). MIT `create_deep_agent` only after wrap; `crew_harness_profile` excludes those builtins, drops `SummarizationMiddleware` (else `/conversation_history/{session}.md` is a transcript dump), and disables the general-purpose `task` subagent; injected `factory=` without `register=` refuses (else builtins stay on); `bind_deep_agent` / `execute_capability` / `execute_capabilities` / `run_open_ticket` / `run_batch` require `TokenBudget` (else unbounded spend); wrap `skill_body` refuses and does not spend; over-budget wrap / ticket does not execute (ticket stays open); `skills` / `memory` / `subagents` / `system_prompt` / `middleware` / `backend` / `response_format` / `debug` / transcript checkpointer refuse. HITL on known writes (`export_pptx` / `item.intake` / `amend.apply` / `call_action` need `operator_confirm=True`), OpenWork-shaped `search_capabilities` / `execute_capability` (ungranted / builtin / billing-bypass / skill_body refuse; leave-machine needs OV; `execute_capability(ov=)` POSTs skill ids; session permissions drop builtins; `execute_capabilities` is cap-2), cap-2 parallel (hard refuse above 2), verify, budget, ledger (refuses skill_body on append), OV gate (`skill` kind refused until a registry row exists; `register_from_kb` / `register_index` mint that row from a Netie-KB index id, never a body), parent-run graph (default child kind is `service`, not `skill`), factory (PRD slice refuses without out-of-scope; WIP 2 epics; close updates the epic task list; `index()` drops prompts), ticket runner (Cortex refusal on the board, ticket stays open, prompt never goes to a child; leave-machine names POST skill ids via `run_open_ticket(ov=)` / `run_batch(ov=)` / `wrap_deepagents_tools(ov=)` / `execute_capability`; Cortex tools stay on `prepare_tool` and never hit `refuse_crew_gate`; `board_from_runs` stitches Factory + graph runs + skill ids via `board_index`), session view (ids only, skill ids, no transcript), checkpoint/summarise (ids and counts only; resume cannot recover a prompt; skill ids + source persist; persist/resume/`checkpoint_graph` default to `graph.ov.registry`; summarise counts skill ids, not bodies), `seat_router.py`. Child jobs that still carry `skill_body` / transcript, HITL writes without `operator_confirm`, or Deep Agents builtins are refused and do not spend budget. Tools Cortex or OpenVault refuse do not run. This is not Deep Agents and not a second `dag_runner`.

---

## 2. Entry points (planned)

| Surface | Role |
|---|---|
| Crew board (absorb Control) | Factory tickets/epics + run/ledger/refusal/skill-id cards via `board_from_runs`; no prompts; no dag_runner |
| Session view | one live run: ids, todos, permissions, hand-off id, skill ids; no transcript |
| Skill browser | Netie-KB promotions via `register_from_kb` / `register_index` (id + source only; no skill_body) + `skills/` directory; pick, demote, improve |
| Runner | pull open GitHub tickets, execute embedded prompts, emit DONE/BLOCKED/NEEDS-YOU/FAILED |
| Seat router | dispatch a ticket into a licensed Cursor or Claude Code session the operator already pays for |

No CLI required for v0. HTTP only if Cortex already exposes the contract Crew needs; do not add a parallel API surface "because Crew wants JSON."

---

## 3. Trust boundaries (planned - fail closed)

| Boundary | Enforced by | Bypass that would make Crew wrong |
|---|---|---|
| What work to do | GitHub Issue with epic parent + embedded prompt | a free-form chat that implements unrouted requests |
| What may be read/written | Cortex manifest + action registry + ledger | Crew calling DuckDB, the filesystem, or the network directly |
| Which key / which model | OpenVault FreeRoute + leave-machine | Crew reading `env.local` or a Grok Bot reconstructed secrets bridge |
| Licensed-seat use | operator's own Cursor / Claude Code login | Pointer-clicking a vendor UI to dodge a meter; cookie/2FA harvest |
| Verification | a different run than the implementer (R-0003) | the runner marking its own ticket done |
| Concurrency | WIP: 2 epics, ticket batching by shared mental model | "spawn millions of agents 24/7" |

If a tool cannot go through Cortex `tool_runner`, Crew does not get that tool.

---

## 4. What we depend on, and what we do not copy

| Need | Closest | Action |
|---|---|---|
| Harness (subagents, summarise, skills, HITL, checkpoints) | `langchain-ai/deepagents` 0.7.9 (MIT, on LangGraph) | **Depend.** Wrap every tool with Cortex gates. Their default is "trust the LLM"; Talon README says it is not a production security boundary. Ours is the opposite. `bind_deep_agent` -> `create_deep_agent(tools=require_wrapped(...))` with `crew_harness_profile` that excludes filesystem / `execute` / `task` / `write_todos`, drops `SummarizationMiddleware` (else `/conversation_history/{session}.md` is a transcript dump), and disables the general-purpose subagent. `bind_deep_agent` requires `TokenBudget`. Wrap `skill_body` refuses and does not spend; over-budget wrap does not execute. Injected `factory=` without `register=` refuses. Extra factory knobs (`system_prompt` / `middleware` / `backend` / `permissions` / `skills` / `response_format` / `debug`) refuse. Empty wrap refuses. Extra unwrapped names refuse. Known writes need `operator_confirm=True`. Deep Agents builtins `ls` / `read_file` / `write_file` / `edit_file` / `delete` / `glob` / `grep` / `execute` / `task` / `write_todos` refuse even if a Cortex gate would allow (`task` is ungoverned fan-out; use `crew_parallel` cap-2). Checkpoints and summarise are ids/counts only (`scripts/crew_checkpoint.py`); they do not persist a transcript. Summarise counts skill ids. `checkpoint_graph` defaults to `graph.ov.registry`. |
| Shared session UX, capability MCP into Cursor/Claude Code, org policy | `different-ai/openwork` (OpenCode-powered Cowork-class app) | **Study.** Reuse the *ideas* (session, search_capabilities / execute_capability, Den-like policy). Do not vendor the desktop; AirGPT + Pointer already exist. |
| Route into licensed Cursor / Claude Code / Codex seats | Pattern only | **Reimplement original.** `scripts/seat_router.py` queues a ticket into a seat the operator already pays for. It does not click a vendor UI. Grok Bot / pointer-drive names refuse as `billing-bypass product`. Do not vendor `b-nnett/grok-bot-0.18-reconstructed`. |
| Tickets | GitHub Issues + Projects | Already chosen. Crew projects them. Not Plane.so, not Jira, not Netie-KB. |
| Board / ledger views | `Netie-AI/netie-control` (thin, internal) | Merge the UI into Crew. Retire the product name. |
| Computer use on the *customer's* desktop | Pointer | Keep. Crew may *ask Cortex* to use Pointer. Crew is not a second clicker. |
| Learning / skills | Netie-KB | Findings -> rules/skills. Tickets never live here. |

---

## 5. Factory mapping (already specified, Crew only runs it)

Canonical prompts live in `Internal/Agents/AGENT_SYSTEM.md`. Crew does not author new agent types without a constitution change.

```
  PRD Agent     slice PRD -> epics (irreversibility order)
  Epic Agent    epics -> tickets; completeness re-derived from code
  Ticket Runner one (or a batched) ticket; different run verifies
  Skill miner   customer scolding / defects -> KB finding -> skill or prompt patch
```

Department functions (presales, sales, security, frontend, devops, feedback) are **skill files** loaded when a ticket's role field matches, not always-on processes.

Status line, every hand-off:

```
DONE      <id>  <what became true>  <verified-by>
BLOCKED   <id>  waiting on <owner/repo#N> in <repo>  <one line why>
NEEDS-YOU <id>  <the decision only you can make>
FAILED    <id>  <what broke>  <what was tried>
```

---

## 6. Data stores (planned)

| Store | Where | Rule |
|---|---|---|
| Tickets / epics | GitHub | source of truth |
| Board projection | local cache, rebuildable | never a second backlog |
| Skills | Netie-KB + `skills/` in Crew | generated copies of KB promotions |
| Session transcripts | Crew disk, hashed; optional Cortex ledger append for writes | no silent local-only writes that matter |
| Seat credentials | OpenVault only | Crew holds a handle, not a key |

---

## 7. Shipped vs scaffold

**Shipped:** no Crew product repo. Netie `scripts/crew_*.py` is the portable wrap/verify/budget/ledger/gate the Crew repo must import (`register_from_kb` / `register_index` are ids-only), not a runtime to pretend is Crew.

**Scaffold that must not be mistaken for shipped:** Netie Control's 12 files, Constructor's 11 files, any Grok Bot agent list sitting in another product. Those are inputs to a migration (prompt-packs -> tickets), not a runtime to transplant.

---

## 8. Verify (when a repo exists)

Until then, this TAS is unverifiable as a *product* and must be reported as such. The wrap tests in `scripts/test_*.py` are the contract.

```
NEEDS-YOU TAS-CREW  create Netie-AI/Cortex-Crew (or fold Control and rename)
                    then stamp with netie_init.py and replace this document
                    with measurements against code
```

When it exists: ruff/mypy/pytest as for any Python surface; plus the Netie wrap tests copied in; plus Deep Agents tools only via `require_wrapped` + `wrap_deepagents_tools`.

---

## 9. Honest summary

Crew is the right *name* for the factory the founder is already running by hand across Cursor and Claude Code. The failure mode is treating that pain as evidence that we need a second engine, a copied desktop, or a serving stack. The TAS is: one thin operator app, Deep Agents as a library, OpenWork as a UX reference, original seat-router, Control folded in, Cortex still the only brain.
