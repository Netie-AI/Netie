# A. Company structure for Netie, modelled on Huawei (public sources only)

10 Dec 2026. Public sources only. The woshipm.com sources are practitioner articles, not official Huawei material.

## Verified facts

Huawei management system
- Huawei hired IBM in early 1999 to introduce IPD after Ren Zhengfei's late-1997 IBM visit. Rollout went in three phases: rigid 1999-2004, optimization 2004-2007, solidification 2007-2010. https://www.elsevier.es/en-revista-journal-innovation-knowledge-376-articulo-new-product-development-paradigm-from-S2444569X24000222
- IPD as described there has six stages (concept, plan, develop, validate, launch, lifecycle) and four decision checkpoints (DCP): concept, plan, availability, end of life. Technical reviews (TR) sit inside concept, plan and develop. Product teams (PDT) execute. A portfolio team (IPMT) and an investment board (IRB) decide. https://www.elsevier.es/en-revista-journal-innovation-knowledge-376-articulo-new-product-development-paradigm-from-S2444569X24000222
- IBM IPD gates: approve, redirect or cancel; a stop is not a failure. The cross-functional IPMT charters the PDT. https://www.pmi.org/learning/library/institutionalizing-project-management-development-community-4802
- Zhang and Murmann (Cambridge UP, 2020): IPD = cross-functional teams plus standard processes and templates; most other IBM IPD clients failed to implement it. https://www.cambridge.org/core/books/abs/management-transformation-of-huawei/transforming-product-development-at-huawei/D238619B2C0D06AA3547D9D83EA60774
- LTC runs Manage Leads, then Manage Opportunities, then Manage Contract Execution. AR (account) leads early, SR (solution) leads bidding, FR (fulfilment) leads delivery while AR collects cash. A contract handover meeting moves command to delivery; a sponsor settles triangle conflicts. MTL feeds LTC. https://www.woshipm.com/?p=5695738
- Springer chapter on Huawei finance: a billing "iron triangle" (collection, contract, delivery managers) shares joint liability for billing; finance must take part in DSTE and IPD. https://rd.springer.com/chapter/10.1007/978-981-13-7507-1_8
- ITR: intake (log, dispatch by SLA/warranty) -> handling (grade, owner, line 1/2/3 escalation, KB) -> closure (customer callback) -> verification (root cause, prevention). Upsell goes to LTC, product issues to IPD. Metrics: on-time SLA closure, satisfaction. https://www.woshipm.com/?p=5685005
- DSTE has four stages: strategy design, deployment, execution and monitoring, evaluation. Uses a 3-5 year SP plus annual BP. BLM (IBM, about 2004) was adopted by Huawei in 2009, paired with BEM for execution. https://www.woshipm.com/zhichang/5779616.html

Small-firm documentation and delivery
- GitLab handbook top level: company, engineering/product, security, customer success/support/professional services, sales/marketing, finance/people/legal, IT. https://handbook.gitlab.com/handbook/
- 37signals handbook: 16 chapters incl. how we work, rituals, internal systems, code of conduct, titles. https://basecamp.com/handbook
- PRINCE2 management products include business case, project brief, PID, plans, risk/issue/quality registers, lessons log, highlight/checkpoint/exception reports, and end-stage and end-project reports. https://www.projectengineer.net/the-26-project-documents-of-prince2/
- Advisera lists mandatory ISO 9001 documents: QMS scope, quality policy, quality objectives, supplier criteria. Mandatory records include training, requirements review, change control, acceptance conformity, nonconformity, internal audit, management review, corrective action. The page now targets the 2026 revision; check clauses. https://advisera.com/9001academy/knowledgebase/list-of-mandatory-documents-required-by-iso-90012015/
- Palantir Forward Deployed AI Engineer posting: works directly with customers, takes GenAI workflows to production in small teams, feeds field lessons into product, up to 25% travel. https://jobs.lever.co/palantir/ff1029bd-bb6d-4d78-a03e-5f9744d0b798

AI deployment practice
- NIST AI RMF: GOVERN (accountability, oversight roles, inventory), MAP (purpose, users, human oversight, go/no-go), MEASURE (pre-deploy tests, production monitoring), MANAGE (deactivation, incident response, decommission). https://airc.nist.gov/airmf-resources/airmf/5-sec-core/
- InfoWorld (Masood): numeric SLOs and per-request cost budget; eval set from real queries incl. should-refuse cases; rerun evals on every prompt/model/data change; rollback runbooks; human review for high-risk flows; named on-call owner per component. https://www.infoworld.com/article/4178407/how-to-run-enterprise-generative-ai-like-a-production-service.html
- AWS "Five V's" (Oct 2025): Value, Visualize (baseline, success metrics), Validate (real conditions), Verify (governance, operational readiness), Venture (ownership, run team). https://aws.amazon.com/blogs/machine-learning/beyond-pilots-a-proven-framework-for-scaling-ai-to-production/
- BMC: one SLA per service, measurable targets, tie to outcomes (avoid "watermelon effect"), stated exclusions, review on every service change. https://www.bmc.com/blogs/sla-best-practices/

Not verified: Axelos ITIL 4 SLM page returned no body text. Accenture/BCG/McKinsey methods and PMBOK artifacts were not checked.

## Assumptions and judgement calls (not from sources)

1. Huawei-to-Netie mapping. MTL = content and outreach. LTC = your one-PO, phase-fee sale. IPD = your open-source products. ITR = managed operation. DSTE = a yearly plan with a mid-year review.
2. Minimum versions:
   - IPD: two gates per product release. A concept gate covers the problem and the buyer. An availability gate covers evals passed, docs and a security note. One TR before availability.
   - LTC: four gates. Qualify the lead (500+ staff, budget owner, named problem). Bid/no-bid. Contract handover. Phase acceptance before invoice.
   - ITR: one ticket queue, P1-P4 grades, an owner per ticket, a customer callback at closure, and a root-cause note for P1/P2.
   - DSTE: a one-page SP (3 years) and a one-page BP (12 months) with quarterly reviews.
3. Iron triangle = hats, not heads. One person can be AR on deal X and FR on deal Y. The builder should not also sign acceptance on the same deal.
4. AI agents may draft any document. A named human approves every external send, price, contract and production write. This mirrors your gate thesis.
5. Tie each fixed-fee phase's acceptance to a fixed eval set.

## Recommended minimum for Netie

Hats (4 humans + agents)

| Hat | Huawei analogue | Agent help |
|---|---|---|
| Account lead | AR | lead research, CRM hygiene |
| Solution lead | SR | proposal and architecture drafts |
| Delivery lead | FR / PM | status reports, runbook drafts |
| Founder / sponsor | IPMT / sponsor | strategy pack |
| Finance-admin | finance BP | invoice, AR ageing |
| Security owner | (control) | evidence collection |
| Support owner | ITR line 1 | triage, KB search |

RACI for lead-to-cash (R does, A owns, C consulted, I informed)

| Step | Account | Solution | Delivery | Founder | Finance |
|---|---|---|---|---|---|
| Qualify lead | A/R | C | I | I | - |
| Bid/no-bid | R | C | C | A | C |
| Proposal + SOW | R | R | C | A | C |
| Contract + PO | R | C | C | A | C |
| Handover meeting | R | C | A | I | I |
| Deliver phase | I | C | A/R | I | - |
| Phase acceptance | C | C | R | A | I |
| Invoice + collect | R | - | I | I | A |
| Change request | R | C | R | A | C |

Engagement method (per phase, fixed fee)
1. Assess: baseline repeat work and pick 1-3 targets. Exit = signed findings + success metrics.
2. Build: agent behind approval gates and an eval set with refusal cases. Exit = evals at agreed threshold + UAT sign-off.
3. Deploy: private server, security review, runbook, rollback. Exit = go-live checklist.
4. Hypercare: fixed window agreed in the SOW. Daily triage, then handover to run.
5. Operate: SLA tier, monthly report, quarterly review.

Change control: any change to scope, prompt, model or data goes through a written change request, an eval rerun and a customer approval.

Document inventory (NOW / FIRST = first customer / LATER)

| Group | Document | Purpose | Owner | When |
|---|---|---|---|---|
| Governance | Strategy + annual plan (SP/BP) | direction, targets | Founder | NOW |
| Governance | Hats + RACI + decision rights | who decides | Founder | NOW |
| Governance | Handbook index | single source of truth | Founder | NOW |
| Sales | Ideal-customer + qualify checklist | lead filter | Account | NOW |
| Sales | Offer catalogue + price sheet | phases, fees | Account | NOW |
| Sales | Proposal / SOW template | scope, acceptance | Solution | NOW |
| Sales | Pipeline / CRM | forecast | Account | NOW |
| Delivery | Kickoff / handover pack | sales to delivery | Delivery | FIRST |
| Delivery | Project plan + RAID log | risks, issues | Delivery | FIRST |
| Delivery | Eval set + acceptance cert | proof of done | Solution | FIRST |
| Delivery | Change request form | scope control | Delivery | FIRST |
| Delivery | Runbook + rollback | operate safely | Delivery | FIRST |
| Delivery | Close / lessons report | learn | Delivery | FIRST |
| Support | SLA tiers + severity matrix | response promise | Support | FIRST |
| Support | Ticket log + KB | ITR record | Support | FIRST |
| Support | Incident / RCA template | P1/P2 review | Support | FIRST |
| People | Onboarding + ways of working | ramp-up | Founder | NOW |
| Finance | Invoice + collection tracker | cash | Finance | NOW |
| Finance | Cash-flow forecast | runway | Finance | NOW |
| Finance | Per-engagement margin sheet | pricing truth | Finance | FIRST |
| Legal | MSA + SOW + NDA templates | contract base | Founder | NOW |
| Legal | DPA (PDPA SG/MY, ID PDP) | personal data | Security | FIRST |
| Legal | OSS licence + contributor policy | open-source products | Solution | NOW |
| Security | Security policy + access register | baseline control | Security | NOW |
| Security | AI system inventory + risk register | NIST GOVERN/MAP | Security | FIRST |
| Security | Customer security questionnaire pack | speed up procurement | Security | FIRST |
| Security | ISO 27001 / 9001 evidence | certification | Security | LATER |

## Sources

Full URLs are given inline at the end of each verified fact.

1. Wang et al. 2024, J. Innovation & Knowledge
2. PMI, IBM IPD
3. Zhang and Murmann, Cambridge UP 2020
4. Springer chapter on Huawei finance
5. woshipm LTC
6. woshipm ITR
7. woshipm DSTE
8. GitLab handbook
9. 37signals handbook
10. PRINCE2 products
11. Advisera ISO 9001 list
12. Palantir FDAI posting
13. NIST AI RMF Core
14. InfoWorld, GenAI as production service
15. AWS Five V's
16. BMC SLA practices
