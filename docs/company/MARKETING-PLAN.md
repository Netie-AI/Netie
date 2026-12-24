# Marketing plan

Owner: account lead
Status: draft

This page says how a four-person firm gets noticed by large companies in Malaysia and Singapore without buying an audience. It covers positioning, channels, a weekly rhythm, video proposals and what we count. Nothing here has produced a result yet.

## 1. Positioning

Netie connects the systems a company already has, lets staff ask and act across them
through AI, and replaces the Excel files people keep by hand. Lead with connect and run;
asking alone sounds like a chatbot.

1. **Connect.** Databases and Excel files in one place.
2. **Ask.** A question that crosses systems, answered with the rows behind it.
3. **Run.** The shared Excel becomes a small app on one database, with a history of changes.

Never pitch Netie as a data finder, a one-page report or anything Ctrl+F on one file could
do. The accountable-AI thesis in `NETIE.md` is the reason buyers can trust it: every
answer shows its source, nothing goes out without a named approval, and it refuses rather
than guesses.

## 2. What we will not do

Each is a named refusal in `exposure/src/netie_exposure/refuse.py`.

| We will not | Refusal code |
|---|---|
| Create fake followers or bot accounts | `fake_followers` |
| Buy followers or join engagement pods | `buy_followers` |
| Buy GitHub stars | `buy_stars` |
| Scrape LinkedIn or take contacts from social sites | `scrape_linkedin`, `harvested_contact` |
| Send bulk mail or load a bought list | `bulk_send`, `bought_list` |
| Automate LinkedIn messages or connection requests | `linkedin_automation` |
| Invent customers, revenue or case studies | `invent_customer` |

## 3. Channels, ranked

The ranking is our judgement for a four-person firm selling to large companies.

1. **Founder-led LinkedIn posts.** The Exposure pack drafts them. A person approves each one. At most one approved post per channel per day (PRD-002).
2. **Short demo videos.** Section 5. A buyer sees the approval step and the log in a minute.
3. **Events.** People met at an event are an allowed prospect source. Dates are from snapshot B; check the organiser before booking.

| Event | Dates in snapshot B | Note |
|---|---|---|
| SEMICON SEA | 25 to 27 May 2027 | Venue not stated |
| ATxSG | 26 to 28 May 2027 | Singapore. Overlaps the row above |
| FMM Manufacturing Supply Chain Expo | 19 to 21 Oct 2027 | Kuala Lumpur (MITEC), about 500 exhibitors |
| KL20 Summit | Next dates not confirmed | Invite only |

4. **Partner route under a prime.** A larger vendor that already passes the buyer's checks holds the contract and we do the field work. The `partner` sequence in the outbound pack is written for this.
5. **GitHub as proof of work.** The code is public at `github.com/Netie-AI`. Stars are earned, never bought.

## 4. Weekly rhythm

Agents are roles in `exposure/crew.yaml`. The founder approves public claims after the claims gate passes (ORGANISATION.md).

| Day | Asset | Who drafts (agent) | Who approves (person) | Where published |
|---|---|---|---|---|
| Mon | Post: one repeat task and what an assistant drafts | linkedin | Founder | Founder's LinkedIn |
| Tue | Video, 60 second cut | marketing drafts the script; a person records | Founder | LinkedIn, native upload |
| Wed | AI news note with a cited URL | news | Founder | LinkedIn |
| Thu | What shipped in the public repos | github | Founder | GitHub org profile, LinkedIn |
| Fri | Numbers review (section 7) | vanguard | Account lead reads | Not published |

`python -m netie_exposure calendar --offline --days 7` drafts the week. `python -m netie_exposure approve <id>` is a dry run until official tokens exist; until then a person pastes the approved text.

## 5. Video ideas (proposals, not results)

None has been recorded. Sample data on screen is fictional and labelled. No customer is named or implied.

| # | Working title | Hook | On screen | Length | Channel |
|---|---|---|---|---|---|
| 1 | Minutes before you sit down | The meeting ended. The minutes are a draft | Assistant drafts minutes; a person edits and approves | 60 s | LinkedIn |
| 2 | Nothing leaves until she says yes | Watch the approval step | Approve, then send back. Both outcomes | 45 s | LinkedIn |
| 3 | Three documents missing | A review pack checked in a minute | 14 sample files, 3 gaps, an owner per gap | 60 s | LinkedIn, site |
| 4 | What the log shows afterwards | Who approved, which files, when | The log for the run in video 3, line by line | 60 s | LinkedIn, site |
| 5 | Ask the log a hard question | "Why did it send that?" | One output traced back to its source files | 45 s | LinkedIn |
| 6 | An AI server goes into a rack | From box to first answer | Install on our own lab unit, said on screen | 90 s | YouTube, LinkedIn |
| 7 | Site survey in ten questions | Before any server is ordered | Power, cooling, floor, network checklist | 90 s | YouTube |
| 8 | The arithmetic of one task | Minutes x times a week x people | A whiteboard sum with the viewer's own numbers | 60 s | LinkedIn |
| 9 | Why we start read-only | Accounts you can switch off | The access request a buyer's IT team would see | 45 s | LinkedIn |
| 10 | What AI cannot do yet: decide | Where the assistant must stop and ask | A task that ends at a person, by design | 60 s | LinkedIn |
| 11 | What AI cannot do yet: messy data | It got this one wrong | A failed draft on sample data, and why | 60 s | LinkedIn |
| 12 | It said "I do not know" | A refusal is a feature | A question with no evidence; the system abstains | 45 s | LinkedIn, GitHub |

Video 8 shows a method, not a saving we have achieved.

## 6. Distribution pipeline per video

1. Record once: one master take of 3 to 5 minutes, screen plus voice.
2. Cut to three lengths: about 15 seconds, the listed length, and the full take.
3. Post natively: upload the file to each channel, not a link to another platform.
4. Reuse as a post: the transcript becomes a text draft for the linkedin agent.
5. Reuse as an email opener: add the link to a follow-up step in `sequences.json`. The first line stays a sentence about that prospect.
6. Every cut passes the claims gate and a person's approval.

## 7. Metrics, counted weekly

| Metric | Where it comes from |
|---|---|
| Briefing requests | `outbound import-briefings` |
| Replies | `outbound report`, stage `replied` (entered by hand) |
| Meetings | `outbound report`, stage `meeting` |
| Followers earned | `python -m netie_exposure growth --followers <n>` |

Rule: no rate is claimed below 300 samples (PRD-003). Until then we report counts only.

## 8. Relation to PRD-002

PRD-002 defines the Exposure pack: drafts with a public source per claim, a human approval gate, named refusals. This page is the plan for using it. It adds no product, no orchestrator and no paid tool. The 100,000-follower figure there is a target, not a forecast. Outbound is PRD-003 and OUTBOUND-PIPELINES.md.

## What is measured and what is assumed

- Measured: the refusal codes exist and are tested in `exposure/tests/`. Posting is off by default.
- From sources: the event dates are snapshot B. They are a dated record and will go stale.
- Assumed: the channel ranking, the weekly rhythm and every video idea. Nothing from this plan has been published.
- Assumed: that large-company buyers here read LinkedIn. No snapshot measured it.
- Not known: follower count today, and whether a LinkedIn company page with API access exists (open question in PRD-002).

## Sources

- docs/bin/research-2026-12/B-market-malaysia.md (snapshot B, events)
- [NETIE.md](../../NETIE.md) (thesis)
- [PRD-002](../../Software%20Blueprint/Exposure/PRD-002-organic-public-exposure.md), [PRD-003](../../Software%20Blueprint/Exposure/PRD-003-outbound-pipeline.md)
- [exposure/README.md](../../exposure/README.md), `exposure/crew.yaml`, `refuse.py`
- [ORGANISATION.md](ORGANISATION.md)
