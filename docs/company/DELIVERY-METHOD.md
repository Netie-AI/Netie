# Delivery method

Owner: delivery lead
Status: draft

This page says how one engagement runs, from the first site visit to managed operation. It gives the phases, what each side does, the entry and exit criteria, and the evidence the customer signs. It is method, not experience: no paid engagement has run yet, so correct it after the first one.

## Phases

Each phase is a fixed fee. A phase ends when the customer signs its acceptance, and only then is it invoiced (PROCESS-MAP.md, lead to cash, gate 4).

| Phase | What we do | What the customer does | Deliverable |
|---|---|---|---|
| Assess | Interview the teams, write down the repeat work, record starting numbers, pick one to three targets | Gives one hour with each team lead and names a sponsor | Findings: work map, ranked task list, data access and security plan |
| Build | Build the assistant behind an approval step, build the evaluation set, test against the customer's examples | Sends real examples of the work and names who approves each action | Assistants for the roles in scope, the evaluation set, a test report |
| Deploy | Install on the customer's servers or cloud region, pass the security review, write the runbook and rollback | Creates limited accounts, runs the security review, signs each test | Live system, runbook, rollback steps |
| Hypercare | Triage every day for a window fixed in the SOW, fix, then hand over | Reports issues to one queue and joins the triage | Handover pack, results against the starting numbers |
| Operate | Monitor, fix, add tasks, train, report | Names one owner, who approves each new task | Monthly report, updated runbook |

| Phase | Entry criteria | Exit criteria | Acceptance evidence |
|---|---|---|---|
| Assess | Signed order. Access is read-only | The sponsor signs the findings and the success measures | Signed findings |
| Build | Signed findings. Data access and security plan agreed | The evaluation set passes at the agreed threshold and user acceptance is signed | Evaluation report, signed user acceptance |
| Deploy | Build accepted. Accounts and servers ready | Go-live checklist complete | Signed go-live checklist |
| Hypercare | System live | The window ends and the customer's owner accepts the handover | Signed handover |
| Operate | Handover signed. Service terms are in the SOW | Renewed or closed at the agreed term | Monthly report against the starting numbers |

Phase names and exits follow snapshot A. Customer tasks follow the landing services file.

## Change control

Any change to scope, prompt, model or data takes three steps, in this order:

1. A written change request: what changes, why, and the effect on fee and dates.
2. A rerun of the full evaluation set.
3. A written customer approval.

Nothing changes in production before step 3. The account lead and delivery lead raise the request. The founder approves any fee change (snapshot A).

## The evaluation set

- Built from the customer's real tasks, not invented samples.
- Includes cases the assistant should refuse.
- Fixed for the phase, and phase acceptance is tied to it (snapshot A).
- Rerun on every change to prompt, model or data.
- After any tightening, rerun everything and show that nothing valid became refused (`NETIE.md` section 5 rule 5).
- Every result states the number of cases. A clean run on n cases only bounds the error rate at 3/n (rule 7).
- The solution lead owns it. The person who built the assistant does not sign the result.

## Handover and runbook

The customer receives the code, steps, checks and runbooks (landing services file). The runbook holds:

1. What runs where, with a named owner per component.
2. Start, stop and health checks.
3. How to switch off the assistant's accounts in one step.
4. Rollback steps.
5. The change procedure and how to rerun the evaluation set.
6. Severity grades, contacts and incident steps.
7. Backup, restore and decommission.

## Severity grades (template)

Copy this table into the SOW and agree the targets there. This page sets no hours.

| Grade | Meaning (template wording) | Response target | Update rhythm | Root-cause note |
|---|---|---|---|---|
| P1 | Service down, or a wrong output left the system | agreed in the SOW | agreed in the SOW | Yes |
| P2 | A main task is blocked and a workaround exists | agreed in the SOW | agreed in the SOW | Yes |
| P3 | Minor fault, work continues | agreed in the SOW | agreed in the SOW | No |
| P4 | Question or request | agreed in the SOW | agreed in the SOW | No |

Keep one set of targets per service, state the exclusions, and review them on every service change (snapshot A).

## Status reporting

- Assess, build and deploy: a one-page status every week.
- Hypercare: daily triage.
- After launch: results against the starting numbers at 30, 60 and 90 days (landing services file).
- Operate: a monthly report and a quarterly review (snapshot A).

An agent drafts each report. The delivery lead approves and sends it.

## Close-out and lessons

At the end of an engagement the delivery lead writes a one-page close-out and lessons note: what was promised, what was accepted, what went wrong, what to change. A reusable lesson is filed as a Netie-KB finding (`F-####`), as `OPERATING_MODEL.md` requires. A recurring finding may become a rule. Remove customer names and data first (DR-0003 rule 7).

## Link to the four controls

`NETIE.md` section 3 names four controls. An engagement uses the same four.

| Control in `NETIE.md` | In an engagement |
|---|---|
| Manifest-enforced reads | The assistant uses accounts the customer creates, limited per system, as set in the data access plan |
| Hash-chained ledger | The evidence log: what was read, which model was used, who approved and when |
| Actions as the only write path | The human approval step: anything that leaves the system waits for a named person, with no bypass for agents |
| Abstain over guess | The refusal cases in the evaluation set |

The products that implement these controls are not sellable yet (`STATUS.md`), and snapshot E lists open gaps in them. So on an engagement each control is proven on what the customer sees (`NETIE.md` section 5 rule 1), whatever tool provides it.

## What is measured and what is assumed

- Measured: nothing. No paid engagement has run, so no phase length, pass rate or response time is known.
- From sources: phases, exits, change control and the evaluation set rules come from snapshot A.
- Assumed: the weekly status rhythm, the runbook list and the severity wording are this page's judgement.
- Assumed: tying acceptance to a fixed evaluation set is a judgement call in snapshot A.
- Not set here: response targets, the hypercare window and the acceptance threshold. Each is agreed in the SOW.
- Not legal advice. A commercial lawyer should review the SOW and acceptance wording.

## Sources

- docs/bin/research-2026-12/A-company-structure.md (snapshot A)
- docs/bin/research-2026-12/E-platform-catalogue.md (snapshot E)
- [NETIE.md](../../NETIE.md), sections 3 and 5, and [STATUS.md](../../STATUS.md)
- [Internal/Workflow/OPERATING_MODEL.md](../../Internal/Workflow/OPERATING_MODEL.md)
- [Internal/Rules/DOCUMENT_SYSTEM.md](../../Internal/Rules/DOCUMENT_SYSTEM.md), section 3
- [docs/decisions/DR-0003-services-line-handbook-and-rendered-site.md](../decisions/DR-0003-services-line-handbook-and-rendered-site.md)
- `lib/services.ts` in the landing repo
