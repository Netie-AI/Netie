# Outbound pipelines

Owner: account lead
Status: draft

This page is the operating guide for the outbound engine in `exposure/` (PRD-003): the flow, four pipelines, rules by country, the guards in the code and the checks before the first live send. No message has been sent yet. It is not legal advice. A lawyer confirms the country rules before the first live send.

## 1. The flow

```
source -> prospect -> opener (agent) -> draft -> approve (person) -+-> send (email, capped)
                                                                   +-> send by hand, mark-sent
stage (person records) <- reply <----------------------------------+
```

Sending is off unless `--live` is passed and `EXPOSURE_OUTBOUND_SEND=1` is set. The prospect store is personal data and lives outside the repo.

## 2. The four pipelines

Agent roles are in `exposure/crew.yaml`. Agents draft and record only. Commands are from `exposure/README.md`; those marked (cli) are in `cli.py`.

### 2.1 Cold email

- Sources allowed: `inbound`, `referral`, `event`, `public_page`, `registry`, `tender`. Never a bought list or a social site.
- Agents: prospector finds the contact and its source. writer drafts the opener from a public page.
- Human step: a named person approves each message.

```
python -m netie_exposure outbound add --company "Acme Sdn Bhd" --contact "Aina Rahman" \
  --email ops@acme.example --country MY --segment operations \
  --source-kind public_page --source-url https://acme.example/contact
python -m netie_exposure outbound draft 1 --opener "One sentence about THEM, from a public page."
python -m netie_exposure outbound approve 1 --by "Your Name"
python -m netie_exposure outbound send 1            # dry run, prints what would go
python -m netie_exposure outbound report            # funnel counts, no personal data
```

For Malaysia the `add` above is refused until `--basis "<why this contact is allowed>"` is added (cli).

### 2.2 LinkedIn by hand

- Sources allowed: the same six. A LinkedIn URL is refused as a source.
- Agent: writer drafts. No agent sends, connects or reads LinkedIn.
- Human step: a person approves, sends from their own account, then records it.

```
python -m netie_exposure outbound draft 1 --opener "..." --channel linkedin_manual   # (cli)
python -m netie_exposure outbound mark-sent 2                                        # (cli), after approve
```

LinkedIn does not permit software that scrapes or automates activity (snapshot D2).

### 2.3 Tenders and quotations

- Sources allowed: official portals (snapshot B). Malaysia: government ICT tenders need Ministry of Finance supplier registration, codes 210101 to 210107. Singapore: GeBIZ publishes quotations and tenders, and a foreign company can hold a GeBIZ ID. Indonesia: foreign firms may join only international tenders and must partner locally.
- Agent: bid_desk watches the portals and drafts the six answers.
- Human step: the founder decides. Nothing is auto-submitted.

```
python -m netie_exposure outbound tender-add --title "..." --buyer "..." --country MY --url https://...   # (cli)
python -m netie_exposure outbound tender-decide 1 --yes buyer_known scope_fits eligible can_staff margin_ok   # (cli)
```

The rule is in SALES-PLAYBOOK.md section 8.

### 2.4 Investors and programmes

- Sources allowed: a warm introduction first, then the investor's own public page.
- Agent: investor_desk drafts from the `investor` sequence.
- Human step: the founder approves and sends each one. Commands as 2.1 with `--segment investor`.

| Programme (snapshot B) | Caution |
|---|---|
| NVIDIA Inception: free, no equity | Excludes consulting and outsourced development firms |
| Cradle CIP Spark and CIP Sprint: conditional grants | Intake not shown. Sprint requires owned IP |
| Jelawang Capital | Funds venture firms, not startups directly |
| Google for Startups Accelerator SEA | Intake closed |

Our services line is consulting. Apply only as the product side, with true statements: the products are open source and not sellable yet.

## 3. Rules by country

Snapshot D2 was built from excerpts, not full legal texts.

| Country | What the snapshot found | What the pack does | Not confirmed |
|---|---|---|---|
| Malaysia | Consent-first. No business-contact carve-out found | A cold source (`public_page`, `registry`, `tender`) needs a recorded basis of 15 characters or more, or `add` is refused | Whether the proposed spam framework is in force. Whether a role address is personal data |
| Singapore | Rules bite at bulk: more than 100 similar messages in 24 hours, 1,000 in 30 days or 10,000 in a year (snapshot D). Bulk mail needs an `<ADV>` subject label, a postal address and a working unsubscribe (snapshot D2). An opt-out must be honoured within 10 business days | Ceiling of 30 a day per mailbox, default 15, plus rolling ceilings of 900 in 30 days and 9,000 in 365 days, so the pack never reaches a bulk limb. Every message carries identity, postal address and a stop line | Whether non-bulk cold email needs a label. The label rule itself was read from a regulator checklist, not the schedule to the Act |
| Indonesia | The data law lists several lawful bases and has no specific rule on marketing email (snapshot D) | Treated as consent-first until a lawyer says otherwise | Which basis covers business outreach |

## 4. Deliverability basics (snapshot D2)

1. Authenticate the sending domain with SPF, DKIM and DMARC before the first send, at any volume.
2. Keep volume low: default 15 a day, hard ceiling 30.
3. Keep the stop line. Every draft ends with "Reply STOP" and every sent email carries a `List-Unsubscribe` header.
4. Honour opt-outs fast. One mailbox provider expects 48 hours. Our rule is the same day: `outbound suppress <email-or-domain> --reason "..."` (cli).
5. Watch complaints: that provider says stay under a 0.1% spam rate.
6. Not built yet: address verification before first send, automatic pause on bounces, and a one-click unsubscribe endpoint. Snapshot D lists all three as guards a larger sender needs. At 15 a day they are done by hand: a hard bounce is suppressed the same day.

## 5. The guards

| Rule | Refusal code | Test |
|---|---|---|
| No send without a named approval | `send_without_approve` | `test_no_send_without_a_named_approval` |
| Approval covers the exact text. A change after approval blocks the send | `text_changed_after_approval` | `test_approval_covers_the_exact_text` |
| Dry run unless `--live` and `EXPOSURE_OUTBOUND_SEND=1` | none: labelled dry run | `test_send_is_a_labelled_dry_run_by_default`, `test_cli_round_trip_stays_dry` |
| Suppression checked at add, draft and send | `suppressed_contact` | `test_suppression_*` |
| No bought lists | `bought_list` | `test_prospect_needs_a_provable_source` |
| No contacts from social sites | `harvested_contact` | `test_prospect_needs_a_provable_source` |
| Cold contact in MY or ID needs a recorded basis | `consent_first_country` | `test_consent_first_country_needs_a_recorded_basis` |
| Every draft has a personal opener | `no_personal_opener` | `test_draft_needs_a_personal_opener_and_sender_identity` |
| Every draft has sender identity and opt-out | none: plain error | `test_draft_carries_identity_and_opt_out` |
| Claims gate on every draft | none: plain error | `test_draft_refuses_denied_claims` |
| Daily cap per mailbox, hard ceiling 30 | `bulk_send` | `test_daily_cap_holds_and_bulk_is_refused` |
| Rolling 30-day and 365-day ceilings | none: the send returns an error | `test_rolling_caps_stay_under_the_bulk_limbs` |
| A reply ends the sequence | none: plain error | `test_a_reply_stops_the_sequence` |
| LinkedIn and WhatsApp are sent by hand | `linkedin_automation` on request; plain error in `send` | `test_manual_channels_are_never_sent_by_code` |
| A failed send is recorded on the row | none | `test_failed_send_is_recorded_not_hidden` |

## 6. Before the first live send

| # | Check | Owner |
|---|---|---|
| 1 | Sender identity set: name, legal entity, postal address, reply address (SIMULATIONS.md gap 10) | Founder |
| 2 | Sending mailbox and domain chosen, with terms that allow this use (gap 11) | Founder |
| 3 | The named sender's employment contract and work pass allow selling (gap 12) | Founder |
| 4 | SPF, DKIM and DMARC pass on the sending domain | Security owner |
| 5 | A lawyer has confirmed section 3 | Account lead |

## 7. Daily routine for the founder (20 minutes)

1. (2 min) Run `outbound report`.
2. (3 min) Read replies. Suppress every opt-out first. Record the rest with `outbound stage <id> replied` (cli).
3. (10 min) Approve up to 15 drafts, one by one. Reject any opener that is not about that company.
4. (3 min) Send approved emails. Send LinkedIn messages by hand and run `mark-sent`.
5. (2 min) Look at open tenders. Decide or drop.

## What is measured and what is assumed

- Measured: every guard in section 5 has a test in `exposure/tests/test_outbound.py`.
- Measured: no results. No touch has been sent.
- From sources: country rules and mailbox figures are snapshot D2. Portals and programmes are snapshot B.
- Assumed: the same-day opt-out rule and the 20 minute routine.
- Open: gaps 9 to 12 in SIMULATIONS.md. The store is empty and no sender is set.

## Sources

- docs/bin/research-2026-12/D2-outbound-law-check.md (snapshot D2)
- docs/bin/research-2026-12/D-outbound-marketing.md (snapshot D: bulk limbs, mailbox provider rules, tool licences, tender thresholds)
- docs/bin/research-2026-12/B-market-malaysia.md (snapshot B)
- [PRD-003](../../Software%20Blueprint/Exposure/PRD-003-outbound-pipeline.md)
- [exposure/README.md](../../exposure/README.md), `exposure/crew.yaml`
- [outbound.py](https://github.com/Netie-AI/Netie/blob/main/exposure/src/netie_exposure/outbound.py), `refuse.py`, `cli.py`
- [SIMULATIONS.md](SIMULATIONS.md), [SALES-PLAYBOOK.md](SALES-PLAYBOOK.md)
