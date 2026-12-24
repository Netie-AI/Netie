# PRD-003 - Outbound pipeline (prospects, tenders, investors)

**Product:** Exposure (Cortex-crew marketing pack)
**Owner:** founder + marketing specialist
**Status:** draft - first slice shipped in `exposure/` (`outbound.py`), sending off
**Repos in scope:** `Netie-AI/Netie` (`exposure/`); reads `Netie-AI/landing` leads API
**Decision record:** `docs/decisions/DR-0003-services-line-handbook-and-rendered-site.md`

---

## 1. Press release

### Fifteen honest emails a day. A person signs every one.

**Netie Exposure now runs outbound: it keeps the prospect list, drafts each message from a
sentence written about that one company, waits for a named person to approve it, and only
then sends. It refuses bought lists, scraped contacts and bulk mail.**

A four-person firm cannot afford a sales team and cannot afford to burn its domain either.
The usual answer is a sequencer that mails thousands of strangers. That gets a small firm
blocked by mailbox providers and, in Singapore and Malaysia, into trouble with the law.

Exposure outbound is the opposite shape. A prospect enters only with a source that can be
shown: they filled in the briefing form, someone referred them, we met them at an event, or
the address is printed on their own site. An agent writes one sentence about that company
from a public page. The pack fills the rest from a short sequence, adds who we are and how
to stop us, and runs the same claims gate as every public post. Nothing leaves until a
person approves that one message by name. LinkedIn and WhatsApp messages are drafted here
and sent by hand.

The same store tracks tenders with a six-question bid or no-bid, and investor
conversations as a separate segment.

> "I approve fifteen messages over coffee. I can see where each contact came from, and when
> someone says stop, they stay stopped." - *founder, first week of use*

Run `python -m netie_exposure outbound report` to see the funnel.

---

## 2. FAQ

### External

**Is this a cold email tool?**
It is a personal outreach tool with a hard ceiling of 30 emails per mailbox per day and a
default of 15. It will not send a message without a personal opener and a named approval.

**Where do contacts come from?**
Inbound briefing requests, referrals, events, the prospect's own public pages, official
registries and tender notices. Never a bought list. Never LinkedIn or other social sites.

**Does it send LinkedIn messages?**
No. It drafts them. A person sends them and records that they did.

**What happens when someone opts out?**
The address or the whole domain goes on a suppression list. It is checked when a prospect
is added, when a touch is drafted, and again at send time.

### Internal - the questions we cannot answer yet

**Q: Will anyone reply?**
Unknown. No touch has been sent. The success assertion below is the first measurement.

**Q: Which mailbox sends?**
Unknown. The Spacemail terms ban bulk cold email. Personal volumes may be acceptable, and
that needs reading against the current terms before the first live send. A separate sending
subdomain is the safer default.

**Q: Who is the named sender, and may they sell?**
Open. A sender who is employed elsewhere needs to check that contract and, in Singapore,
the conditions of their work pass before their name goes on commercial outreach. The pack
cannot check this. It only refuses to draft without a full sender identity.

**Q: May we cold email a named person in Malaysia at all?**
Not settled. The excerpts read for `docs/bin/research-2026-12/D2-outbound-law-check.md` say
Malaysian law is consent-first for direct marketing with no confirmed business-contact
carve-out. The pack therefore refuses a cold contact in Malaysia or Indonesia unless a
basis is recorded on the row. A lawyer's answer decides whether that rule relaxes.

**Q: How does the pack keep an employer's name out of drafts?**
Names that must never appear are stored as hashes in `claims_deny_hashed.json`, so this
public repo does not spell them out. Any draft containing one is refused, with no negation
exception. Add a name with `python -m netie_exposure hash-name WORD`.

**Q: Do we have the registrations a tender needs?**
Not verified. `eligible` is one of the six answers, and a no there is always a no-bid.

---

## 3. Success assertion (customer seat)

WHEN the founder approves 15 drafted touches a working day for 20 working days
THE SYSTEM SHALL show, from `outbound report`, at least 300 sent, every one with an
approver name, zero sends to a suppressed address, and the count of replies and meetings,
so that the reply rate is a measured number and not a hope.

WHEN asked to load a bought list, harvest LinkedIn, skip approval or mail in bulk
THE SYSTEM SHALL refuse with a named code and store nothing.

Three hundred is the floor for the first claim about reply rate (R-0010).

---

## 4. Out of scope

- Bulk or automated cold email, warm-up networks, rotating mailboxes
- Scraping, enrichment from social sites, bought or traded lists
- LinkedIn, WhatsApp or SMS automation of any kind
- A CRM. This is a prospect store with stages. If it outgrows SQLite, adopt a permissive
  open-source CRM through the adoption lane (DR-0002). Do not grow one here
- Auto-submitting tender bids
- Storing prospect data in any git repo
- Legal advice. Country rules live in `docs/company/` with their sources

---

## 5. Slice (irreversibility)

1. **FOUNDATION** - prospect, touch, suppression and tender tables outside the repo
2. **BOUNDARY** - named refusals, approval gate, dry run default, daily cap
3. **CAPABILITY** - sequence drafts per segment, briefing import, bid or no-bid
4. **SURFACE** - `python -m netie_exposure outbound ...`
5. **DEMO** - not done. First live send needs: sender identity, sending mailbox,
   SPF/DKIM/DMARC on the sending domain, and the founder's go

---

## Feedback ledger

| # | Date | Raised in | Feedback | Routed to | Outcome |
|---|------|-----------|----------|-----------|---------|
| F1 | 2026-12-10 | cloud agent | Sales automation engine: cold email, bids, LinkedIn, investors, Malaysian industries, agents doing the pipeline | this PRD | `exposure/src/netie_exposure/outbound.py`, sending off |
