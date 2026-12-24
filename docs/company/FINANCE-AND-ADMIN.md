# Finance and admin

Owner: finance and admin
Status: draft

This page says how a four-person Malaysian services company keeps its books, gets paid and stays filed. Netie is pre-revenue, so this is method, not experience. It is not tax or accounting advice. Every rate and threshold is from snapshot C and must be checked before use.

## Entity basics

| Topic | Rule in snapshot C | Professional |
|---|---|---|
| Company secretary | Lodges the annual return | Company secretary |
| Annual return | Filed through MBRS within 30 days of the incorporation anniversary | Company secretary |
| Audit exemption | Meet 2 of 3: revenue up to RM3m, assets up to RM3m, up to 30 employees. Phased in by financial year (check current value) | Accountant confirms each year |
| Accounting standard | Private entities use MPERS or full MFRS | Accountant |
| Corporate tax | SME rates: 15% on the first RM150k, 17% to RM600k, 24% above, if paid-up capital is up to RM2.5m and gross income up to RM50m (check current value; the source page showed older years) | Tax agent |
| Tax agent | Listed as needed from the start. Filing deadlines: not sourced | Tax agent |

## Quote to cash

Netie sells a fixed fee per phase on one purchase order. "A" is the accountable hat, from the RACI in snapshot A. AI agents draft quotes, invoices and reminders. A named person approves each before it leaves.

1. Quote. Account lead and solution lead write the proposal and SOW: fee per phase, acceptance test per phase, payment milestones. Finance and admin checks steps 6 to 8 before the price goes out. A: founder.
2. Purchase order. One PO covers the agreed phases. No work starts without a signed contract and PO. A: founder.
3. Handover meeting. Account lead hands the deal to delivery. A: delivery lead.
4. Phase acceptance certificate. Delivery lead runs the fixed evaluation set. The customer signs the certificate. The person who built the work does not sign acceptance for our side. A: founder.
5. Invoice. Raised only against a milestone the customer has signed: the order, or a phase acceptance certificate. Account lead prepares it. A: finance and admin.
6. E-invoice rule. E-invoicing was phased in by revenue band, with an exemption below RM3m annual revenue (check current value). Large buyers may require e-invoices anyway. The accountant confirms.
7. Service tax rule. Service tax is 8% and covers professional, consultancy, IT and management services. Registration is required above RM500k of taxable services in 12 months (check current value). Track the rolling 12-month total. The tax agent confirms.
8. Withholding tax checks, before quoting.
    - Paying a non-resident: section 109B 10% (services in Malaysia), section 109 royalty 10%, section 107A 10% plus 3%. Remit within 1 month or pay a 10% increase (check current value).
    - Singapore customer: fees for technical or management services performed in Singapore face withholding at the prevailing corporate rate. The exact percentage is not confirmed. Where the work is done matters.
    - Indonesian customer: not sourced.
    - The tax agent confirms each case.
9. Collection. Account lead chases. Finance and admin keeps the ageing list. A: finance and admin.
10. Change request. A change to scope, prompt, model or data needs a written request, a rerun of the evaluation set and customer approval. A fee change needs a revised PO first. A: founder.

## Chart of accounts (minimal)

The accountant assigns the codes.

| Group | Account |
|---|---|
| Revenue | Field assessment |
| Revenue | Assistant builds |
| Revenue | Private AI servers |
| Revenue | Model migration and tuning |
| Revenue | Managed operation and training |
| Cost of delivery | Delivery staff time booked to engagements |
| Cost of delivery | Subcontractors, including licensed electrical workers |
| Cost of delivery | Hardware and parts supplied to a customer |
| Cost of delivery | Model, cloud and software usage for engagements |
| Cost of delivery | Travel and site costs |
| Operating expenses | Salaries and statutory contributions |
| Operating expenses | Professional fees (secretary, tax agent, lawyer, auditor) |
| Operating expenses | Insurance |
| Operating expenses | Certification and registration fees |
| Operating expenses | Sales and marketing |
| Operating expenses | Software, hosting and office |
| Balance sheet | Bank |
| Balance sheet | Trade receivables |
| Balance sheet | Accepted work not yet invoiced |
| Balance sheet | Customer payments received before acceptance |
| Balance sheet | Trade payables and accruals |
| Balance sheet | Tax and statutory contributions payable |
| Balance sheet | Share capital and retained earnings |

## Month-end close

1. Reconcile every bank account to its statement.
2. Match each invoice issued to a signed milestone.
3. List accepted phases not yet invoiced. Invoice them or record them.
4. Record supplier bills and staff claims.
5. Book staff time and costs to each engagement.
6. Post payroll and statutory contributions. Confirm they were paid.
7. Check the 12-month taxable services total against the service tax threshold, and yearly revenue against the e-invoice threshold.
8. Check payments to non-residents for withholding tax and the one-month remittance.
9. Update receivables ageing and send the chase list to the account lead.
10. Update the cash-flow forecast and each engagement margin sheet.
11. Founder reads the three numbers and signs off the close.

The three numbers the founder reads monthly:

| Number | Meaning |
|---|---|
| Cash runway | Months of cash left at current net monthly spend |
| Receivables ageing | Unpaid invoices by age since invoice date |
| Margin per engagement | Phase fees less delivery costs booked to that engagement |

Until the first invoice, only cash runway has a value.

## Payroll and statutory contributions

All from snapshot C. Check current value for each.

| Contribution | Rule | Trigger for Netie |
|---|---|---|
| EPF | Employer 13% on wages up to RM5,000, 12% above | First employee on payroll |
| SOCSO | First category: employer 1.75%, employee 0.5% | First employee on payroll |
| EIS | 0.2% each | First employee on payroll |
| HRD levy | Mandatory 1% at 10 or more Malaysian staff; optional 0.5% at 5 to 9 | Malaysian headcount reaches 5, then 10 |

Not confirmed: the current SOCSO and EIS wage ceiling, and whether EPF is mandatory for foreign workers. Snapshot C gives rates, not registration steps. The accountant confirms.

## Tools

The choice is open. No vendor is recommended here. The tool must do:

1. Double-entry bookkeeping with the chart above.
2. E-invoice submission to the tax authority system.
3. Service tax reports.
4. Receivables ageing and cost per engagement.
5. Full export, so we can change tools.

Bank details, price floors and signed contracts stay out of this public repo (DR-0003).

## What is measured and what is assumed

- Measured: nothing. Netie has issued no invoice and closed no month with this checklist.
- Assumed: Netie is a Malaysian private company (Sdn Bhd). No filing was checked.
- Assumed: the chart of accounts and close checklist. No accountant has reviewed them.
- Assumed: "first employee on payroll" as the contribution trigger. Snapshot C does not state it.
- Every rate and threshold is a snapshot and can change.

## Sources

- docs/bin/research-2026-12/C-compliance-legal-finance.md
- docs/bin/research-2026-12/A-company-structure.md
- docs/decisions/DR-0003-services-line-handbook-and-rendered-site.md
- Netie-AI/landing repo, lib/services.ts (payment milestones)
