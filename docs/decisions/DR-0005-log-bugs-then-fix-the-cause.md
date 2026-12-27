---
status: accepted
date: 2026-12-27
decision-makers: founder
---

# DR-0005 - Log a bug first, fix the cause once

## Context and Problem Statement

An agent that meets a bug outside its task does one of two things today. It mentions the bug in
chat, where the next session never sees it. Or it patches the spot, and the next agent copies
the patch. On 2026-12-27 the founder asked for Lauren Tan's advice to become a rule: have the
agent log recurring bugs to a `bugs.md` file, look for the pattern, and fix the root cause. He
also asked to compare it with Found Issues by AltDoug (MIT) and improve on it.

The founder's law already says "fix the root-cause class, not the symptom". Nothing recorded the
sightings, so nobody could see a class. DMS had 141 open issues and Cortex 150 on 2026-12-27.

## Considered Options

| | `bugs.md` by habit | Found Issues 4.3.0 | This decision |
|---|---|---|---|
| Writes the bug down | yes, free text | yes, one checked line | yes, one checked line |
| Next session knows | if it reads the file | yes, a hook says so | if it reads the rule |
| Shows a shared cause | a person looks for it | no, it groups by file | yes, every line names its cause |
| Fix | the root cause | smallest change, one bug at a time | one ticket and one fix per cause |
| Notices a fix that did not hold | no | no | yes, a returning cause is due at once |
| "Fixed" must be proven | no | yes, a second agent tries to break it | yes, the guard file must exist |
| Two branches log at once | conflict | its own merge command | git's `merge=union` |

Read in the Found Issues source at `0a2289b`, not run by us. Its published trials (60 of 60 bugs
written down with it, 0 of 60 without) are its author's own.

Not chosen: installing the plugin. Its list sits at `docs/found-issues.md` and needs an em dash,
which `scripts/check_docs.py` refuses, and it has no field for the cause. Reconsider if agents
forget to log: its hook after each commit is the part we do not have.

## Decision Outcome

1. A bug outside your task is one line in `BUGS.md`, then you carry on.
2. Three open lines with one cause become one ticket and one fix at the root. A cause that comes
   back after a fix is due at the first line.
3. The fix comes with a test or lint that fails without it, named in the closed line.
4. Fix at once, do not log: a bug in your own change, one that blocks you, lost data, or a wrong
   figure a customer sees.
5. Security holes, keys and customer data never go in the file. The repos are public.
6. Say "pre-existing" only after running the old code and seeing it fail there.

`BUGS.md` is the sixth governed file. The five-file law is amended to six.

## Consequences

Positive: a pattern is visible after three sightings, and one fix replaces several.

Negative: one more file. Two single bugs with different causes can sit open for a long time, and
that is accepted. Two agents can name one cause differently, so read the causes already in the
file before naming a new one. A due cause does not turn CI red, because that would block the
agent who only reported it.

Not verified: that GitHub's merge button honours `merge=union`. Local git does, and a test shows
it. Not measured: whether agents keep the habit without a hook.

## Confirmation

`scripts/test_bug_log.py`, run by `make ci`.
