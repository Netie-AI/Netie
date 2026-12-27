# CLAUDE.md - Netie constitution repo

Law for this repo only. `NETIE.md` wins over everything here. Gate: `make ci`.

## Hard rules

Each names its enforcer. "None" means it is a wish, not a control.

1. **Laptop-ASCII in docs.** No em dash, en dash or curly quote. Enforcer: `scripts/check_docs.py`.
2. **No provider key in git.** Enforcer: `scripts/secrets_scan.py` via `scripts/test_secrets_scan.py`.
3. **Generated files are regenerated, never edited.** `ecosystem/ECOSYSTEM.md` comes from
   `ecosystem/catalog.json` via `python3 scripts/ecosystem.py render`. Enforcer:
   `test_table_is_current` in `scripts/test_ecosystem.py`.
4. **Fork and rebrand only a permissive upstream.** n8n, Dify, Open WebUI, NadirClaw and
   Routerly are not forkable. Enforcer: license-class gate in `scripts/ecosystem.py`,
   proved able to fail in `scripts/test_ecosystem.py`.
5. **Never edit an upstream LICENSE, NOTICE or copyright line.** Enforcer: the tool re-hashes
   the license file after a rebrand and refuses on drift. Same test file.
6. **No upstream tree in this repo, only patch series** in `ecosystem/overlays/<slug>/`.
   Enforcer: 2 MB file cap in `test_no_secrets_or_trees_in_ecosystem_dir`. Weak: it cannot
   see a tree split into small files.
7. **A stage number is a claim.** Stage 1 needs an overlay whose base matches the catalog
   pin (enforced). Stage 2 and 3 have no enforcer yet: do not raise them without a test.
8. **`STATUS.md` stays at 60 lines or fewer.** Enforcer: `scripts/check_docs.py`.
9. **Never push to a product repo from here, never commit `Keys.txt`.** Enforcer: none for
   push (token is 403 on products); `.gitignore` for keys.
10. **Say what is measured and what is assumed.** Enforcer: none. Review it.
11. **Log it, then fix the cause (DR-0005).** A bug outside your task is one line in `BUGS.md`.
    Three with one cause, or one that came back, is one fix at the root. Enforcer for the
    lines: `python3 scripts/bug_log.py check` via `make ci` (and `scripts/test_bug_log.py`).
    For the habit: none.
12. **Shared rules (DR-0007).** Estate-wide rules in `rules/SHARED_RULES.md`. Keep that
    shared rules file identical; do not edit a copy to "improve" it. Enforcer for the
    checkable lines: `python3 scripts/bug_log.py check`. The rest: review.

## Commands

```
make ci                                    # compile + docs gate + every scripts/test_*.py
python3 scripts/bug_log.py                 # bugs by cause, and which cause is due
python3 scripts/bug_log.py check           # fail on a lying BUGS.md line; warn on a due cause
python3 scripts/rule_drift.py              # report generated-rule drift on public remotes; never writes
python3 scripts/ecosystem.py validate      # catalog gate
python3 scripts/ecosystem.py render        # rewrite ecosystem/ECOSYSTEM.md
python3 scripts/ecosystem.py drift         # network: re-hash every upstream license
python3 scripts/ecosystem.py clone SLUG DIR && python3 scripts/ecosystem.py apply SLUG DIR
python3 scripts/ecosystem.py rebrand SLUG DIR --overlay   # cut stage 1 from a pristine clone
```

## Map

`NETIE.md` what we are. `README.md` front door. `STATUS.md` state. `TAS/ESTATE-GAP.md`
distance to analogues. `rules/SHARED_RULES.md` estate-wide agent rules. `ecosystem/` catalog,
generated table, overlays. `docs/decisions/` DRs. `docs/patches/` sibling-repo patches.
`scripts/` portable contracts and gates.

Read this before any edit. This file does not amend `NETIE.md`. A change to a product boundary is a pull request against `NETIE.md` with a stated reason.

## Rank

1. `NETIE.md` (constitution)
2. `docs/decisions/DR-0001-one-decision-layer.md` (one decision layer)
3. this file
4. `TAS/ESTATE-GAP.md` (measured analogue gaps, not a wish list)

## What this repo is

`Netie-AI/Netie` is the constitution plus portable contracts in `netie/` and `scripts/`. Product applications live in their own repositories. This checkout is not a monorepo of those apps and not a place to drop upstream trees.

`.gitignore` already ignores `OmniRoute/`, `llm-router/`, and `deepagents/`. Leave them ignored.

## Before coding

Read, in order:

1. `NETIE.md`
2. this file
3. `STATUS.md` (60-line cap)
4. `TAS/ESTATE-GAP.md` when the change touches an analogue
5. `docs/ACCESS.md` when the change needs another remote

Then read the module you will edit and its `scripts/test_*.py`.

## Upstream classification

Classify every external project before reading its source into this tree or a product patch.

| Class | License situation | Allowed move |
|---|---|---|
| A | Permissive license that allows the intended use, modification, and redistribution | Depend on it, or port a named behavior in original code. Keep copyright, `LICENSE`, and required attribution. Record the upstream URL and the license in the commit or in `TAS/ESTATE-GAP.md`. |
| B | Source-available, restricted, unclear, or non-compete (example: OpenWork `ee/` is FSL) | Do not copy the tree. Public docs and the allowed interface only. Reimplement behind a Netie contract, or skip. |
| C | Proprietary or no license (example: `b-nnett/grok-bot-0.18-reconstructed` has no SPDX license) | Do not copy source, assets, or trademarks. A study note is not a clone target. |
| D | Incompatible with how that Netie repo is distributed | Do not merge the code. An optional adapter is allowed only when the license allows that adapter. |

`Distill` means: name the capability, keep the smallest legal implementation, put it behind a Netie interface, test it, and credit upstream. It does not mean removing copyright, removing a license, or calling upstream code a Netie original.

## Refuses already recorded

Do not re-open these without a new decision record:

- Vendoring Grok Bot reconstructed. Seat routing stays original code in `scripts/seat_router.py`.
- Vendoring or license-stripping OmniRoute, OpenWork `ee/`, the Deep Agents tree, xyflow, Guacamole, UACC, Palantir, AnythingLLM, Perplexity Computer, n8n, or Activepieces.
- A serving engine inside Cortex. Plane 1 is rented. OpenVault may sit in front of a hosted runtime. It does not become that runtime.
- A second `dag_runner`. Crew, Control, AirGPT, Pointer, and Constructor are plane 4. Cortex is the only plane-3 engine.
- Control as a sibling product. It is the Crew board view.
- Constructor is not n8n and not a second graph runtime. It compiles a canvas to Cortex IR.
- Credential, 2FA, SMS, or password interception. OpenVault is consented custody.
- Pointer or Crew as a billing bypass into another vendor's meter.
- A standing army of agents. WIP law is two epics. `DR-0001` item 9.
- New product names that are not in `NETIE.md` (OpenWiki, Studio, a second gateway). A new product starts as a PRD, not as a cloned repo.

Deep Agents is an allowed dependency (`deepagents` extra, MIT), under Cortex `tool_runner` and `crew_harness_profile`. Depending is not vendoring.

## Product boundaries

| Name | Plane | Is | Is not |
|---|---|---|---|
| OpenVault | 2 | Keys, FreeRoute, leave-machine and deploy gate | An agent loop or a model server |
| Cortex | 3 | Governed execution: manifest, ledger, actions, abstain | A model server or a UI |
| DMS / Spaces | 4 | Connects granted sources, answers with evidence, runs governed apps | The engine or a data finder |
| AirGPT | 4 | Customer shell | A second vault or orchestrator |
| Pointer | 4 | Desktop client. Intents go to Cortex | A second orchestrator |
| Cortex-Crew | 4 | Team of helpers on Cortex, sold in the bundle. Code: `CortexOS/crew` | A second Cortex |
| Control | 4 view | Board projection of Crew | Guacamole, Kubernetes, or a decision layer |
| Constructor | 4 | Canvas compiled to Cortex IR | n8n, Activepieces, or `dag_runner` |
| FreeIDE | 4 | Coding surface | The deploy console (that is OpenVault) |

Safe path: app -> Cortex -> OpenVault -> run -> Cortex -> app. A path that skips a box is a bug.

## Contracts in this repo

Product repos import `netie.*` after `uv add git+https://github.com/Netie-AI/Netie.git`, except Cortex, which already owns the package name `netie`. Cortex gets `docs/patches/cortex-netie-path.patch` instead. Callers are listed in `netie/__init__.py` and `scripts/netie_init.py`.

Do not `uv add` this package into Cortex.

## Verify

make ci

That is `python3 -m compileall -q scripts netie`, `python3 scripts/check_docs.py` (required files, laptop-ASCII, every `scripts/test_*.py`), and `python3 scripts/bug_log.py check`.

Laptop-ASCII in corpus text: `-`, `->`, straight quotes. No em dash, en dash, or curly quotes.

## Shared rules in another repo

Copy `rules/SHARED_RULES.md` identically. Point `AGENTS.md` and `CLAUDE.md` at it. Copy
`scripts/bug_log.py` and run `python3 scripts/bug_log.py check` in CI (a list entry that
is not the canonical form, or a `[fixed:]` path that is not a non-empty code or config
file inside the repo, fails; three open lines with one cause warn and do not fail).

Each repo keeps a short index naming the check that enforces each rule. This repo's index
for the shared file:

| Rule | Check |
|---|---|
| 1, 2 | `python3 scripts/bug_log.py check` |
| 9 (keys in git) | `scripts/secrets_scan.py` via `scripts/test_secrets_scan.py` |
| 3-8 | none yet |

A new lesson becomes a type, lint rule or test before it becomes another written rule.
Do not add another written rule for something a check can enforce.

`rules/SHARED_RULES.md` is reference law that `CLAUDE.md` points at, not a seventh governed file.
The six files stay `CLAUDE.md`, `docs/ACTIVE.md`, `STATUS.md`, `CHANGELOG.md`,
`PARKING_LOT.md`, `BUGS.md`. Do not re-stamp another repo's generated block until
dms#1142, Cortex#627 and netie-control#30 are decided. Drift vs `scripts/netie_init.py`
is `python3 scripts/rule_drift.py` (report only, public remotes).

## Completion

A change is done when `make ci` passes, the doc you touched still matches the code, secrets are absent, and any upstream use still has its license and copyright. Do not claim a latency, a score, or production readiness that a test did not measure.
