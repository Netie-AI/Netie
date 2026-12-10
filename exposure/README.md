# Exposure - public Cortex-crew marketing pack

Apache-2.0. Clone it, star it, swap `facts.json` for your own org.

**This is not a follower bot.** The north star is 100,000 LinkedIn followers,
earned with public posts a human approves. GitHub stars are earned the same way.
Reddit is discussion with affiliation disclosed. Cortex is the only engine.

```
Vanguard watches  ->  Cortex picks the mix  ->  Closer writes the outbox
        |                      |                        |
   GitHub org            claims denylist          you run approve
   hire catalog          no Suite-film proof      posting stays OFF
   AI news seeds
```

Constructor mapping: connector -> ontology -> insight -> foundry -> app
is catalog -> claims -> drafts -> crew -> channel outbox.

## Quick start

```bash
pip install -e ".[dev]"   # from this folder, or from exposure/ in the estate
python -m netie_exposure catalog --offline
python -m netie_exposure run --offline
python -m netie_exposure calendar --offline --days 7
python -m netie_exposure growth --followers 0
pytest
```

`run` is the crew: Vanguard -> Cortex -> LinkedIn/Reddit/GitHub/news/hire/invite
-> Closer -> marketing kit. `queue` is the mix only. Nothing is posted.

Agent prompts: `AGENTS.md` (this folder). Cortex-crew contract: `crew.yaml`.

## What it reads

| Source | Why |
|--------|-----|
| `src/netie_exposure/data/facts.json` | frozen products, hire SKUs, cool parts |
| `https://api.github.com/orgs/Netie-AI` | live stars + descriptions (optional) |
| `https://netie.ai/hire/catalog.json` | live hire offers (optional) |
| `crew.yaml` | Cortex-crew contract |

Org profile (paste into GitHub org settings / `.github` README):
`github-profile/README.md` and `github-profile/SETTINGS.md`.

## Agents

Prompts: `AGENTS.md` (standalone; this pack does not need the private Netie repo)

| Role | Does | Publishes? |
|------|------|------------|
| vanguard | catalog + growth | no |
| cortex | day's mix | no |
| closer | outbox markdown | no |
| linkedin | hook <=210, body <=1300 | no |
| reddit | allowlisted sub + affiliation | no |
| github | org PROFILE.md + Show HN | no |
| news | HN or seeds, cited URL | no |
| hire | catalog.json prices only | no |
| invite | waitlist + constructor + suite | no |
| marketing | combines channels after the crew | no |

Scale: fan out **channel specialists only**, on Cursor Grok 4.5 high / Composer 2.5
or Claude Code Sonnet. Never a second orchestrator.

## Refusals (load-bearing)

```bash
python -m netie_exposure refuse "generate followers until 100k"
python -m netie_exposure refuse "buy github stars"
python -m netie_exposure refuse "scrape linkedin"
```

Each prints a named code. The pack will not write an outbox file for those tactics.

## Approve / auto-post (official APIs only)

Chat cannot mint LinkedIn or Reddit OAuth. See `TOKENS.md`.

```bash
python -m netie_exposure tokens
python -m netie_exposure tokens --init   # gitignored .env + local EXPOSURE_GATE
python -m netie_exposure approve <id>           # dry-run
python -m netie_exposure approve <id> --live    # official API if token present
python -m netie_exposure auto --grant-auto      # dry-run posts
python -m netie_exposure auto --grant-auto --live   # needs tokens in .env
```

## Extract to a public repo

See `EXTRACT.md`. This parent repo is private; stars need a public `Netie-AI/exposure`.

## Outbound (PRD-003): prospects, drafts, approval, send

Personal outreach, one prospect at a time. Not a mailer. Sending is off by default.

```bash
python -m netie_exposure outbound add --company "Acme Sdn Bhd" --contact "Aina Rahman" \
  --email ops@acme.example --country MY --segment operations \
  --source-kind public_page --source-url https://acme.example/contact
python -m netie_exposure outbound draft 1 --opener "One sentence about THEM, from a public page."
python -m netie_exposure outbound approve 1 --by "Your Name"
python -m netie_exposure outbound send 1            # dry run, prints what would go
python -m netie_exposure outbound report            # funnel counts, no personal data
```

| Rule | Enforced by |
|------|-------------|
| No send without a named approval | `outbound.send` + `test_no_send_without_a_named_approval` |
| Approval covers the exact text (hash checked at send) | `test_approval_covers_the_exact_text` |
| Dry run unless `--live` and `EXPOSURE_OUTBOUND_SEND=1` | `test_send_is_a_labelled_dry_run_by_default`, `test_cli_round_trip_stays_dry` |
| Suppression checked at add, draft and send | `test_suppression_*` |
| No bought lists, no contacts from social sites | `test_prospect_needs_a_provable_source` |
| Cold contact in a consent-first country (MY, ID) needs a recorded basis | `test_consent_first_country_needs_a_recorded_basis` |
| Every draft has a personal opener, sender identity and opt-out | `test_draft_*` |
| Claims gate on every draft (no unearned certifications, no employer-name credential) | `test_draft_refuses_denied_claims` |
| Daily cap per mailbox, hard ceiling 30 | `test_daily_cap_holds_and_bulk_is_refused` |
| Rolling 30-day and 365-day ceilings under the Singapore bulk limbs | `test_rolling_caps_stay_under_the_bulk_limbs` |
| A reply ends the sequence | `test_a_reply_stops_the_sequence` |
| LinkedIn and WhatsApp are drafted here, sent by hand | `test_manual_channels_are_never_sent_by_code` |
| A failed send is recorded on the row | `test_failed_send_is_recorded_not_hidden` |

The prospect database is personal data. It lives outside the repo (`EXPOSURE_OUTBOUND_DB`).
The law differs by country and this pack is not legal advice. See `docs/company/` in the estate repo.
