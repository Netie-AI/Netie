# AGENTS.md

Law: `CLAUDE.md` (read first). Shared: `rules/SHARED_RULES.md`. What we are: `NETIE.md`. State: `STATUS.md`. Map: `README.md`.
Gate: `make ci`. Upstream forks: `ecosystem/ECOSYSTEM.md`, tool `python3 scripts/ecosystem.py --help`.
Never strip a license, fork a non-permissive upstream, or commit a key.

Read `CLAUDE.md` before editing. Then read `NETIE.md`. If any file disagrees with `NETIE.md`, `NETIE.md` wins.

Upstream rule: depend, port with the required notices, or reimplement. Do not vendor a tree, strip a license, or present upstream code as Netie's. Classification and the refuse list are in `CLAUDE.md`.

Verify with `make ci`.

Skills and watchdog live in this repo, not in chat.

1. Read `STATUS.md`.
2. Read `.cursor/AGENTS.md` and load the matching `.cursor/skills/*/SKILL.md`.
