---
status: proposed
date: 2026-12-27
decision-makers: founder
---

# DR-0007 - Shared rules are one file, and CI checks the ones a machine can check

## Context and Problem Statement

Each Netie repo keeps its own prose rules. The same mistakes come back: a bug is patched at
the spot, a `BUGS.md` line is free text, a `[fixed: ...]` line names a test that is not
there, and a gate is loosened to go green. The checker `scripts/bug_log.py` already lives
in this repo (DR-0005) but the documented command is a Windows laptop path, which does
not run on Linux CI, and CI never invokes `check`.

On 2026-12-27 the founder asked for one shared rules file, copied identically into DMS and
Cortex in parallel, and for CI to enforce what a machine can check. Netie Lead drafted
`rules/SHARED_RULES.md` from that request. He then said an agent's memory should be the
codebase itself (types, lint rules, tests). Session handoff checkpoints stay; do not add
another written rule for something a check can enforce.

## Considered Options

1. Keep per-repo prose and no CI check. Rejected: the bugs keep repeating.
2. Fold the nine rules into `NETIE.md`. Rejected: `NETIE.md` is the constitution, not the
   operational list, and product repos do not copy it as their agent contract.
3. Fail CI when a cause has three open lines. Rejected: DR-0005 already said a due cause
   must not turn CI red, because that blocks the agent who only reported it.
4. One shared file, byte-identical across repos, with CI failing only on a malformed line
   or a missing guard, and warning on a due cause. Chosen.

## Decision Outcome

1. Canonical file in this repo: `rules/SHARED_RULES.md` (the shared rules file). Do not
   edit a copy to "improve" it. DMS and Cortex keep identical copies at the same relative
   path.
2. This is not a seventh governed file type. The six files remain `CLAUDE.md`,
   `docs/ACTIVE.md`, `STATUS.md`, `CHANGELOG.md`, `PARKING_LOT.md` and `BUGS.md`.
   `rules/SHARED_RULES.md` is reference law that `CLAUDE.md` points at. Repo-local hard
   rules stay in that repo's `CLAUDE.md`.
3. Enforcer for rule 2 (and the guard half of rule 1): `python3 scripts/bug_log.py check`.
   Exit 1 on a list entry that is not `- [state] YYYY-MM-DD place | cause | text`, on
   `[fixed: path]` that is not a non-empty code or config file inside the repo, or on
   `[fixed: path::node]` whose named function is missing. A cause with three open lines,
   or one that came back, prints a warning (`WARNING:` locally, GitHub Actions
   `::warning::` on CI) and does not fail. `rule_drift.py` reads each public repo's
   default branch (constructor is `landing-9-first-path`), not a hardcoded `main`.
4. Rules 3 to 9 stay review until they have their own test. Do not weaken an existing gate
   to make this land.
5. Public repos: no secrets, keys, customer data, private hosts, or laptop paths in the
   shared file or in the documented check command.
6. Each repo keeps a short index naming the check that enforces each shared rule. A new
   lesson becomes a type, lint rule or test before it becomes another written rule. Do not
   add another written rule for something a check can enforce. Keep the shared rules file
   identical across repos.
7. Generated CLAUDE.md / AGENTS.md / README.md / `.cursor/rules/netie-system.mdc` blocks
   are compared with `scripts/netie_init.py` by `python3 scripts/rule_drift.py`. Report
   only. Public remotes, no private credentials. Do not re-stamp another repo until
   dms#1142, Cortex#627 and netie-control#30 are decided.

## Consequences

Positive: every agent in every repo reads the same nine rules, and a lying `BUGS.md` line
fails Linux CI instead of sitting until a person notices.

Negative: product repos must copy the file; it will drift if someone edits their copy.
Identical copies are the contract until a later DR adds a hash check across remotes.

## Confirmation

`scripts/test_bug_log.py`, `scripts/test_agent_docs.py` and `scripts/test_rule_drift.py`,
run by `make ci`. `make ci` and `.github/workflows/docs-ci.yml` both run
`python3 scripts/bug_log.py check`. Network drift report:
`python3 scripts/rule_drift.py` via `.github/workflows/rule-drift.yml` (not `make ci`).
