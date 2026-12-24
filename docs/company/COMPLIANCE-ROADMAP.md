# Compliance roadmap

Owner: security owner
Status: draft

Netie holds no certification today: no ISO certificate, no SOC 2 report, no trust mark, no government registration. This page lists what buyers ask for, the order we plan to get it in, and what makes us start each item. It is not legal advice; each row names the professional needed.

## Where we stand

Nothing is held, and no buyer or auditor has tested a control. What exists is a delivery method with a human approval step and logs, and this plan.

## Roadmap

"planned": we intend to do it and the trigger sets when. "not started": we do it only if the trigger happens. Neither means anything is held. Cost and time are from snapshot C, or B where marked.

| # | Item | Why a buyer asks | Trigger | Cost or time | Professional | Status |
|---|---|---|---|---|---|---|
| 1 | Company basics: secretary, annual return, books, tax agent | Vendor onboarding | Now | Not sourced | Company secretary, tax agent | planned |
| 2 | PDPA programme: processing record, DPO check, breach runbook, transfer clauses | Processors are liable | Now | Not sourced | Lawyer, for clauses | planned |
| 3 | Contract set ([LEGAL-PACK.md](LEGAL-PACK.md)) | Processor contract required; bank terms | Before first bank or government-linked deal | Free reference clauses | Lawyer | planned |
| 4 | Malaysia Digital status | Opens MDEC grants | Before first grant application | RM1,000 paid-up; 2 knowledge workers and RM50k yearly spend in 12 months (B) | Not sourced | planned |
| 5 | MOF supplier registration, codes 210104, 210106 | Government ICT tenders need it | First government tender targeted | ePerolehan 0.4% per invoice, cap RM4,800 (B) | Not sourced | planned |
| 6 | HRD Corp training provider | Buyer claims training from levy | First deal with training | RM1,000, valid 1 year (B) | None | planned |
| 7 | Indemnity and cyber insurance | Often a bid condition | Before first enterprise contract | Singapore example: S$1k a year for S$250k cover | Insurance broker | planned |
| 8 | CSA Cyber Essentials | Low-cost proof; covers AI and cloud | First Singapore deal | Valid 2 years; subsidy only for Singapore-incorporated SMEs | None | not started |
| 9 | ISO/IEC 27001 | Recognised standard in bank contracts | First bank or critical-sector prospect | Not sourced | Certification auditor | planned |
| 10 | ISO/IEC 42001 | AI governance proof | After item 9, or a tender asks | Not sourced | Certification auditor | planned |
| 11 | SOC 2 | Mainly US and multinational buyers | Only if asked | Vendor estimates: Type I US$5k to 20k; Type II US$7k to 100k+, 3 to 12 months | Audit firm | not started |
| 12 | DPTM (SS 714) | Singapore data-intermediary proof | Singapore personal-data work | Valid 3 years | Certification body | not started |
| 13 | ISO 9001, CSA Cyber Trust | Some public tenders | A tender requires it | Not sourced | Certification auditor | not started |
| 14 | Indonesia: PSE and NIB check, DPA to GR 33 | New processor rules | First Indonesian deal | Not sourced | Indonesian lawyer | not started |

Tax registrations are in [FINANCE-AND-ADMIN.md](FINANCE-AND-ADMIN.md).

## Rules by country

All from snapshot C. Check each is still current.

**Malaysia**

1. Processors: the PDPA binds them directly to the Security Principle. Maximum penalty RM1m or 3 years (check current value).
2. Breach: the controller tells the Commissioner within 72 hours and affected people within 7 days after that. The contract must make the processor report promptly, so we tell the customer at once.
3. DPO: needed above 20,000 data subjects, 10,000 for sensitive data (financial data counts), or for systematic monitoring.
4. Transfers abroad: each needs a basis, such as a transfer impact assessment or contract clauses.
5. Cyber Security Act (Act 854): only managed security monitoring and penetration testing need a licence. AI consulting is not listed.
6. Banks: BNM RMiT requires vendor contracts to cover regulator access, sub-contracting, secrecy, recovery, uptime, exit and incident notice (10.48). The bank keeps control of data and keys (10.52). Full list in [LEGAL-PACK.md](LEGAL-PACK.md).
7. AI: the national AI governance and ethics guidelines are voluntary. An AI Governance Bill (three risk tiers, deployer duties, incident reporting) was consulted on but not enacted.

**Singapore**

1. Processors: a data intermediary is bound by the Protection and Retention obligations and needs a written contract.
2. Breach: the customer notifies PDPC within 3 calendar days of judging a breach notifiable. The intermediary tells its client without undue delay.
3. Banks: MAS Guidelines on AI Risk Management are issued, with a transition period. Banks stay accountable for third-party AI and must get vendor assurance.
4. AI: two model frameworks are published, for generative AI and agentic AI. The agentic one names human approval checkpoints.

**Indonesia**

1. Processors: GR 33 is issued, with a start date in snapshot C. It requires a written agreement, audit rights, approved sub-processors and notice to the controller at first opportunity.
2. Breach: report within 3 x 24 hours. Fines reach 2% of revenue.
3. Registration: private electronic system operators, foreign included, register with Komdigi (NIB first).
4. Bank vendor terms and AI governance framework: not sourced.

## What a bank or large buyer will ask

Built from the rules above, not real questionnaires.

| Question | Our answer today | What makes it "yes" |
|---|---|---|
| ISO/IEC 27001 certificate? | Not yet | Audit passed, certificate issued |
| SOC 2 report or ISO/IEC 42001? | No | Items 10 and 11 done |
| Signed data processing agreement? | Not yet | Lawyer-reviewed DPA signed per customer |
| Breach notice inside our window? | Not yet | Runbook written and rehearsed |
| Named data protection officer? | Not appointed | Threshold check per engagement |
| Where is our data, who holds the keys? | By design: your site, your keys | Recorded in each SOW |
| Do you train models on our data? | No, by policy | Clause in the signed MSA |
| Regulator access and audit rights? | Not yet | Bank terms in the MSA |
| Tested backup, rollback, exit plan? | Not yet | Tested on first deployment |
| Insurance? | Not yet | Policy bought (item 7) |
| Human approval and logs for AI actions? | In the method; no live evidence | Logs from a real engagement |

## What snapshot C could not confirm

1. When the Malaysian AI Bill will be tabled.
2. The Act 854 penalty for unlicensed services.
3. The RMiT effective date (its own dates conflict) and its AI appendix.
4. BNM outsourcing and MAS technology risk and outsourcing rules: not read.
5. Singapore PDPA maximum fine and the 500-person breach threshold.
6. Whether GeBIZ accepts a foreign company with no Singapore entity.
7. Whether GR 33 reaches processors outside Indonesia, and whether we need PSE registration.
8. Certification fees, typical indemnity cover in Malaysia, and which personal certificates buyers ask for.
9. That local questionnaires commonly ask for ISO/IEC 27001 or SOC 2.

## What is measured and what is assumed

- Measured: nothing. No audit or buyer questionnaire has been run on Netie.
- Assumed: the roadmap order. It will change with the first real buyer.
- Assumed: the questionnaire list and the statuses. No real questionnaire or filing was checked.
- Every rule is a snapshot. Laws, fees and thresholds change.

## Sources

- docs/bin/research-2026-12/C-compliance-legal-finance.md
- docs/bin/research-2026-12/B-market-malaysia.md
- docs/bin/research-2026-12/A-company-structure.md
