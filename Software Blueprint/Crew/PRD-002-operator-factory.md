# PRD-002 - Operator factory that hosts Cortex (Cortex-Crew)

**Product:** Cortex-Crew (plane 4)
**Owner:** founder
**Status:** draft - not yet sliced. Blocked behind PRD-001 wave 1.
**Repos in scope:** planned `Netie-AI/Cortex-Crew` (or Control folded in). OpenVault already has `POST /api/crew/gate` on PR #44.
**Created:** 2026-08-27

---

## 1. Press release

### See every agent, load every skill, never skip the gate

**Netie Crew is the board the operator lives on: live sessions, role skills from Netie-KB, ticket runners that pull GitHub Issues, and a licensed-seat dispatch into Cursor or Claude Code you already pay for - all of it calling Cortex for brains and OpenVault for keys.**

Today the founder runs that factory by hand across two IDEs. Threads collide. Context windows fill. Skills learned in one chat die in another. Crew makes the factory visible and gated instead of tribal.

It is not a second Cortex. It does not copy OpenWork's desktop, Deep Agents' name, or Grok Bot's reconstruction. It *depends* on Deep Agents (MIT) under Cortex `tool_runner`, *studies* OpenWork's session UX, and *reimplements* a seat router in original code.

> "I dropped into the same live run as the ops lead, redirected it, and the ledger still showed who approved the write." - *internal operator, not a customer yet*

---

## 2. FAQ

### External

**Is this ChatGPT Teams / Claude Cowork?**
No. Cowork-class session UX is the later shape. The product is a gated operator board over *our* engine.

**Can it spawn infinite subagents?**
It can fan out ticket runners. WIP stays two epics. Every tool hits Cortex. Infinite idle department bots are out of scope.

### Internal

**Q: OpenVault PR #44 says Crew is a Cortex git worktree. This PRD says plane-4 app. Which?**
DR-0001 in Netie says plane-4 app; Control is the board view. OpenVault #44 could not see `Netie-AI/Cortex` and treated crew as a Cortex branch. **Founder call on merge of DR-0001.** Until then this PRD assumes the constitution: Crew is an app, Cortex stays the only `dag_runner`.

**Q: Deep Agents security model is "trust the LLM."**
Yes. That is why every tool is wrapped. If the wrap is missing, Crew is wrong.

---

## 3. Out of scope

- Vendoring `b-nnett/grok-bot-0.18-reconstructed`
- OpenWork `ee/` Den (FSL-1.1-MIT, no competing commercial control plane for two years)
- A second ledger or vault
- Customer-facing AirGPT merge
- Starting before PRD-001 Space boundary holds

---

## 4. Success assertion

> **WHEN** an operator opens Crew, pulls one GitHub ticket with an embedded prompt, and the runner calls a tool Cortex would refuse, **THE SYSTEM SHALL** show the Cortex refusal on the board and leave the ticket open. A Deep Agents subagent completing the same ticket without that wrap is a failing test, not a feature. Same-run verify cannot close. A batch that exceeds its token budget leaves remaining jobs FAILED; HITL / Deep Agents builtin / skill_body refusals do not spend budget. `bind_deep_agent` / `execute_capability` / `execute_capabilities` / `run_open_ticket` without a `TokenBudget` refuse (Deep Agents default is unbounded spend). Over-budget tickets stay open. Writes need `operator_confirm=True`. Deep Agents builtins (`ls` / `read_file` / `write_file` / `edit_file` / `execute` / `task` / `write_todos`) are not Crew tools. Ungranted capabilities do not run (`search_capabilities` / `execute_capability`). Checkpoints and summarise are ids/counts only. Leave-machine without OpenVault `allowed=true` does not run. `run_open_ticket(ov=)` / `run_batch(ov=)` / `wrap_deepagents_tools(ov=)` POST skill ids for leave-machine tools; Cortex tools (`warehouse.query`) stay on `prepare_tool`. Cap-2 parallel: `max_in_flight > 2` refuses.

---

## 5. Licensed bootstrap (when the repo exists)

```bash
uv init && uv add deepagents
uv add git+https://github.com/Netie-AI/Netie.git
# or sibling: uv add --editable ../Netie --extra crew
#   from netie.crew import bind_deep_agent, crew_harness_profile, wrap_deepagents_tools, execute_capability
#   from netie.crew import search_capabilities, execute_capabilities, load_den
#   from netie.crew import run_batch, run_open_ticket, board_from_runs, save_checkpoint, summarise
#   from netie.crew import TokenBudget, Factory, dispatch_seat, register_from_kb, register_index
# wrap every tool with Cortex tool_runner; OpenVault crew_gate for leave-machine
# TokenBudget is required on bind_deep_agent and stops the batch; dispatch_seat refuses grok-bot / pointer-drive
# Factory.index drops prompts; max_in_flight > 2 refuses
```

Do not `git clone` OpenWork or Grok Bot into the tree.

---

## 6. Feedback ledger

| # | Date | Raised in | Feedback | Routed to | Outcome |
|---|------|-----------|----------|-----------|---------|
| F1 | 2026-08-27 | founder dump | copy OpenWork+DeepAgents+Grok Bot 10x | out of scope / this PRD | distill, do not copy |
| F2 | 2026-11-20 | Netie constitution session, founder | With `control-netie-board.patch` applied, the netie-control board turns the whole board into `Reading.unreachable` when the projection is over 12000 characters (about 48 open issues; that count was not re-measured here). It refuses to show the board instead of showing a shortened one with a visible label | Netie `docs/patches/` Control lane. No Control PRD exists; Control is the Crew board view. This PRD is not sliced, so this is a PRD amendment | Founder ruling: "Check carefully if they will cause any issues soovle". Parent reading: solve it, after checking carefully that the fix causes no new problem. The founder's scale ruling ("No, scale all five products", DMS ledger) overrides this PRD's s3 line "Starting before PRD-001 Space boundary holds" for this lane only; s3 itself is not amended. Started: one cloud ticket run on its own branch stacked on Netie PR #59. Accepted only when the parent re-runs it on a fresh checkout |
| F3 | 2026-12-22 | DMS session (founder) | Feature, verbatim: "a pure new company in client lapotp, should be abel to scrap all tata accrross differnt paltform", "insights, actions, predicitoin", "stable crm app", "tracking, auditing what agent does and how money flows" | AMEND-F3 below | accepted by the founder, 2026-12-22 |
| F4 | 2026-12-22 | DMS session (founder) | Feature, verbatim: "make cortex crew like an interative grok bot so we cna sell as a bundle", "help user contorl laptop", "integrate with pointer", "scrap datas, collect, ontolgoise follow the guide" | AMEND-F4 below (this row was F2 until 2026-12-24; renumbered, a second F2 existed) | accepted by the founder, 2026-12-22 |

---

### AMEND-F4 (was AMEND-F2) - Crew, Pointer and DMS as one bundle - ACCEPTED - founder, 2026-12-22

**What a customer gets.** One helper on their own computer. They ask in plain words. It
gathers their sales, stock and invoice files, shows each step before it clicks, and puts the
result on the DMS business page. The bundle is existing products. It has no new name.

| Part | Job in the bundle | State on 2026-12-22 |
|---|---|---|
| Crew | Chat, teammates, memory, routines, approval cards | In `Cortex/CortexOS/crew`. The page is written for an operator, not a customer |
| Pointer | See, click and type on the customer's Windows computer | Its 41 test files pass on Linux. No installer |
| Cortex | Decides whether a step is allowed | Required. Pointer refuses without it |
| DropConvert | Turns files into clean text | Exists |
| DMS | What each column means, then the business page | Live on the founder's machine |

**What sells.** Chat shells that work like Grok Bot are already free under permissive
licences (OpenBot, OpenWork, Goose). The bundle is sold on the result: one business page
from the customer's own files, with proof behind each figure.

**Collect, in this order.** (1) A file or export the customer already has. (2) An official
connection. (3) Pointer on a screen the customer is signed in to. (4) A public web page,
only where the site's terms allow it. Never past a login, a paywall or a robot check, and
never lists of private people.

**Then name it.** DMS proposes what each table and column means. The customer accepts or
corrects it. A correction is kept and used next time. That is how the guide improves.

**Upstream choice.** Keep Pointer. If its own reading of Windows controls proves weak, test
`vercel-labs/agent-desktop` (Apache-2.0) behind Pointer as an optional part. Cua Driver
(MIT) is second: its optional vision parts are AGPL-3.0 and stay out. OpenBot is studied,
not used: it gives each bot a separate sandbox computer and needs a paid licence for its
memory service in production. Licences were read from the project pages, not yet from a
pinned commit. No upstream code enters a repo from this amendment.

**Order of work.**
1. Crew reaches Pointer, with every step on the approval card. Draft PR in Cortex.
2. One real run on a Windows laptop: open a file, export it, load it into a Space.
3. A customer view of Crew: ask, see steps, approve, see the page. No operator words.
4. One Windows installer, signed.
5. A second computer that is not the founder's.

**Not in this amendment.** Unattended control of a customer's computer, remote access from
outside, payments, and sending messages for the customer.

**Success.** WHEN a customer asks for their sales page on a clean Windows laptop, THE SYSTEM
SHALL list each step before it acts, run none that was not approved, and show a page whose
figures match a hand check of the same files.

**Founder decisions.** (1) Accept, edit or reject. (2) NETIE.md calls Crew internal today.
Selling it needs that line changed by a pull request. (3) Each customer brings their own
model key or plan. The founder's personal plan is not used for customers.

---

### AMEND-F3 - One place to run a small company - ACCEPTED - founder, 2026-12-22

**What a customer gets.** They type their company name, drop their files or paste a key from
a service they use, and get: customers, deals and tasks in one place, live figures, a
forecast with its past error, a themed deck or workbook, and a list of what each helper did.

**Parts.** Gather (files, pages, services in; clean tables out), company record (customers,
deals, tasks), activity and cost, outputs (deck, workbook, forecast, email draft). The one
contract for them is `docs/COMPANY_APP.md` in the Cortex repo. DMS stays the only place that
answers a question about a figure. Crew does not grow a second data engine.

**Upstream choice.** Macro is AGPL-3.0: ideas only. OpenWorker (MIT) is the pattern for
describing a service. Mem0 and Graphiti (Apache-2.0) and MemPalace (MIT) stay candidates for
long memory, behind Crew's own memory interface, not adopted here. The rebuilt Grok Bot tree
(`mybot`) states in its own PROVENANCE file that it carries no source licence, so nothing
from it may enter a product.

**Not in this amendment.** Sending email or messages without a yes, moving money, storing a
customer's password, or reading a site against its rules.

**Success.** WHEN a company nobody has seen before loads its files on a clean machine, THE
SYSTEM SHALL answer ten questions whose answers were worked out by hand beforehand, show how
many rows it kept and skipped and why, and record every helper action.

**Founder decisions.** (1) Accept, edit or reject. (2) Which online services come first:
HubSpot, Stripe, Shopify and Airtable are built because they need only a key.
