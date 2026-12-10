# D. Outbound marketing pipeline: law, deliverability, LinkedIn, tooling, content, bids, investors
Research date: 10 Dec 2026. Not legal advice. Research was cut short by the coordinator (no more page fetches), so benchmarks, content data and some licences are in "Unverified".

## Verified facts
Law
- SG Spam Control Act: a message counts as commercial if its main purpose is to promote goods, services or business opportunities; it is "unsolicited" without request or consent, and publishing an address is not consent. https://sso.agc.gov.sg/Act/SCA2007
- SG SCA "bulk" means same or similar subject sent above 100 in 24h, 1,000 in 30 days or 10,000 in 1 year; Act applies where there is a Singapore link (sender, recipient or device in SG). https://sso.agc.gov.sg/Act/SCA2007
- SG SCA: messages sent more than 10 business days after an unsubscribe request are treated as not consented. The Act defines dictionary attacks and address-harvesting software. https://sso.agc.gov.sg/Act/SCA2007
- SG PDPC: Do Not Call rules do not cover marketing calls or messages to businesses. https://pdpc.gov.sg/news-and-events/press-room/2016/06/blanket-ban-on-b2b-marketing-messages-may-hinder-legitimate-business-activity
- MY PDPA: individuals may by written notice stop processing for direct marketing; consent generally needed; PDPA has no specific e-marketing rules. 2024 amendment: DPO above set thresholds and breach notification from 1 Jun 2025; cross-border changes from 1 Apr 2025; processors bound by Security Principle. https://www.dlapiperdataprotection.com/?c=MY&t=law
- MY CMA: new s.233A (from the CMA Amendment Act 2025) will ban spam but is not yet in force; MCMC consulted on a UCEM framework (13 to 27 Aug 2025) proposing recorded express or limited implied consent, sender ID and contact details, accurate headers or ad identifier, free opt-out, and bans on harvesting and dictionary attacks. https://www.skrine.com/insights/alerts/august-2025/mcmc-issues-public-consultation-paper-on-spam
- ID PDP Law 27/2022: fully enforceable since 17 Oct 2024; six lawful bases incl. explicit consent and legitimate interest; no specific e-marketing rule; consent can be withdrawn; admin fines up to 2% of annual revenue; PDP Agency not yet set up (KOMDIGI oversees meanwhile). https://dlapiperdataprotection.com/?c=ID&t=law
Deliverability
- Gmail all senders: SPF or DKIM, valid PTR, TLS, RFC 5322 format, spam rate under 0.3%. Bulk (over 5,000/day): SPF and DKIM, DMARC (p=none ok), From alignment, one-click unsubscribe headers plus visible body link. Google advises staying below 0.10%; DKIM 2048-bit recommended. https://support.google.com/a/answer/81126
- Yahoo: SPF or DKIM for all; bulk needs both plus DMARC p=none minimum with alignment, RFC 8058 one-click (POST preferred), visible body link, spam under 0.3%, honour unsubscribes within 2 days. https://senders.yahooinc.com/best-practices/
- Outlook.com: domains sending 5,000+ messages to Microsoft consumer mailboxes must pass SPF and DKIM, publish DMARC (p=none or stronger) and align; failures get NDR 550 5.7.515. https://support.microsoft.com/en-us/outlook/fix-ndr-error-550-5-7-515-in-outlook-com
- RFC 8058: List-Unsubscribe must hold one HTTPS URI; List-Unsubscribe-Post must equal List-Unsubscribe=One-Click; DKIM must cover both headers; no redirect on the POST; use an opaque token. https://www.rfc-editor.org/rfc/rfc8058
LinkedIn
- User Agreement bans bots, crawlers or other software to scrape or copy the Services, and unauthorised automated access; LinkedIn may restrict, suspend or terminate accounts; repeat violations lead to restriction, then permanent restriction. (LinkedIn's own report filed with California AG.) https://oag.ca.gov/sites/default/files/LinkedIn%20California%20Terms%20of%20Service%20Report%20--%20H2%202024.pdf/LinkedIn%20California%20Terms%20of%20Service%20Report%20--%20H2%202024.pdf
- Community Management API (official): manage own company page posts, comments, analytics; vetted product; Development tier first, Standard tier needs a form plus screencast. https://learn.microsoft.com/en-us/linkedin/marketing/community-management/community-management-overview
Tooling licences
- listmonk: AGPL-3.0, self-hosted newsletter/mailing list manager. https://github.com/knadh/listmonk
- n8n: Sustainable Use License, internal business or non-commercial use only; cannot be provided to others for a fee; .ee files need an Enterprise licence. Not OSI open source. https://github.com/n8n-io/n8n/blob/master/LICENSE.md
- Twenty CRM: AGPLv3 core, files tagged "@license Enterprise" need a paid subscription in production; SDK packages MIT. https://github.com/twentyhq/twenty/blob/main/LICENSE
- EspoCRM AGPL-3.0 https://github.com/espocrm/espocrm ; SuiteCRM 8 AGPL-3.0 https://github.com/salesagility/SuiteCRM-Core ; Mautic GPL v3 https://github.com/mautic/mautic/blob/7.x/LICENSE.txt
- Postal MIT https://github.com/postalserver/postal ; Stalwart AGPL-3.0 plus proprietary SELv2 for enterprise features, built-in SPF/DKIM/DMARC https://github.com/stalwartlabs/stalwart
- Reacher check-if-email-exists: MIT, SMTP-level checks, needs outbound port 25; more than small volumes need SMTP proxies. https://github.com/reacherhq/check-if-email-exists
- Cal.com LICENSE file reads MIT (Cal.com, Inc.); README describes Cal.diy fork and "open core". Re-check before use. https://github.com/calcom/cal.com/blob/main/LICENSE
Bidding
- SG MOF: Small Value Purchase up to S$6,000; Quotation (ITQ) up to S$90,000; Tender above S$90,000. Tender Lite (up to S$1m, ICT from Apr 2026) cuts conditions, no security deposit or default LD. Innovative Procurement Partnership: pilot contract, no track record by default. All posted on GeBIZ. https://www.mof.gov.sg/policies/government-procurement/procurement-processes/
- SG Tender Lite: co-created by MOF, ASME and SBF, about 20% fewer contract conditions. https://isomer-user-content.by.gov.sg/166/49570ac5-56d4-439a-9041-2dfdb71c4aa9/18_Tender Lite (20251118).pdf
- MY federal supplies/services: direct purchase up to RM50,000; sebut harga above RM50,000 to RM500,000; open tender above RM500,000 (revision effective 29 Nov 2022). https://mof.gov.my/portal/pdf/TPPA/03-taklimat-mekanisme-pelaksanaan-perolehan-pematuhan-PPPK-bekalan-perkhidmatan.pdf
- MY older MOF page (2016): quotation RM50k-100k invites 5 Bumiputera MOF-registered firms; RM100k-500k invites 5 MOF-registered firms in the code field. MOF registration is the gate. https://mof.gov.my/portal/pdf/bisnes/maklumat-pendaftaran-syarikat/jenis-dan-cara-perolehan-kerajaan.pdf

## Unverified or reported-only
- Malaysia Government Procurement Act 2025 passed Parliament; FMM in May 2026 urged gazetting, so commencement unclear (snippet only). https://www.thestar.com.my/news/nation/2026/05/21/fmm-urges-swift-gazettement-of-government-procurement-act-2025
- SCA Second Schedule detail (<ADV> label, unsubscribe facility, sender contact, accurate subject) not opened; IMDA guide exists (snippet only). https://imda.gov.sg/infocomm-regulation-and-guides/unsolicited-communications/best-practices-for-organisations
- LinkedIn Prohibited software help page (robots-blocked, title only). https://www.linkedin.com/help/linkedin/answer/a1341387
- LinkedIn weekly invite cap of about 100 to 200 is reported by tool vendors, not LinkedIn (snippet only). https://www.salesforge.ai/blog/linkedin-connection-request-limit
- New-domain warm-up and safe volumes (common vendor advice: 20 to 50/day per mailbox, raise slowly over 2 to 4 weeks) are not from any mailbox provider. Treat as a cautious house rule.
- Cold email reply-rate benchmarks, sequence length, WhatsApp norms in MY B2B, LinkedIn/YouTube/TikTok/XHS format data, webinar funnels: not verified this round. Do not quote numbers.
- Odoo CRM licence (Community is LGPLv3 by common knowledge, not opened). ePerolehan, GeBIZ RSS and GLC portal feeds: not checked.
- CAN-SPAM (US): opt-out allowed; needs accurate headers, non-deceptive subject, ad ID, postal address, opt-out honoured in 10 business days. Not opened.
- GDPR/ePrivacy (EU): B2B cold email often relies on legitimate interest but national ePrivacy rules vary; avoid EU targets until reviewed. Not opened.
- Investor norms (warm intro beats cold, 10 to 15 slide deck, one-pager, light data room: cap table, incorporation docs, financials, contracts, IP): general practice, not sourced.

## Per-country "allowed if..." checklist
- SG email: allowed if sender identity and contact shown, working unsubscribe honoured within 10 business days, no harvested or dictionary addresses, accurate subject; add <ADV> label for unsolicited bulk (confirm in Second Schedule). PDPA applies to personal data, DNC does not cover B2B.
- MY email: allowed if PDPA notice given, purpose limited, direct-marketing opt-out honoured at once; prepare now for s.233A (consent record, sender ID, free opt-out).
- ID email: allowed if a lawful basis is documented (legitimate interest assessment or consent) and withdrawal is honoured.
- All: send only to business addresses found on lawful sources (company sites, SSM/ACRA filings, event lists), log source per contact.

## Compliance guardrails the pipeline must enforce in code
1. No message leaves without an approval record (approver id, timestamp, message hash) matching the exact final text.
2. Suppression list (unsubscribes, bounces, complaints, "not interested") is checked immediately before every send; a hit blocks the send.
3. Every email carries sender name, company, physical address, a visible unsubscribe link, and List-Unsubscribe (HTTPS) plus List-Unsubscribe-Post=One-Click, both DKIM-signed.
4. Unsubscribe POST endpoint returns 200 without redirect and writes to suppression within 1 hour (beats Yahoo 2 days and SG 10 business days).
5. Daily cap per mailbox (start 20, max 50) and per domain; send blocked above cap.
6. Cold mail only from a separate sending domain or subdomain with SPF, DKIM (2048-bit) and DMARC aligned; pre-send DNS check fails closed. Never via Spacemail (terms ban bulk cold email).
7. Every contact has a recorded lawful source URL and country; no source, no send. No scraped LinkedIn data.
8. SG-linked unsolicited bulk sends get the <ADV> subject prefix once legal check confirms; flag per country.
9. Every address passes verification (syntax, MX, not role/disposable where needed) before first send; hard bounce suppresses forever.
10. Auto-pause the campaign if bounce rate over 3% or any spam complaint signal, or Postmaster spam rate reaches 0.1%.
11. Max 3 to 4 touches per contact per sequence; stop on any reply.
12. LinkedIn: agents may draft only; no API or browser automation sends invites or messages on personal profiles. Company page posting only via approved Community Management API or manual.
13. Audit log is append-only: draft, edits, approval, send, delivery, reply, unsubscribe.

## Recommended stack
| Need | Tool | Licence | Fit |
|---|---|---|---|
| CRM | EspoCRM (or Twenty core) | AGPL-3.0 (Twenty: avoid Enterprise-tagged files) | Self-host on NAS, REST API for agents |
| Cold sequences | Own small sender in leads API + SMTP of a dedicated provider | own code | Keeps approval gate and caps in code |
| Newsletter (opt-in only) | listmonk (existing) | AGPL-3.0 | Opt-in lists only, not cold email |
| Marketing automation | Mautic | GPL v3 | Later, for nurture of opted-in leads |
| Workflow glue | n8n internal only, or own scripts | Sustainable Use | Fine internally; never resell or host for clients |
| Mail server | Stalwart (inbound/test) or Postal | AGPL / MIT | Home IP is poor for cold sends; use a relay |
| Verification | Reacher check-if-email-exists | MIT | Needs port 25; low volume |
| Lead sources | SSM, ACRA BizFile, company sites | public registries | Log source per contact |
| Tenders | GeBIZ, ePerolehan, GLC vendor portals | n/a | Poll daily; alert to Telegram |
| Scheduling | Cal.com self-host | MIT per LICENSE (re-check) | Booking link in signature |
Paid-but-cheap fallbacks (pricing not verified): Google Workspace or Microsoft 365 mailboxes on a secondary domain; Amazon SES as relay; a commercial verifier such as ZeroBounce or NeverBounce on a pay-per-check plan.

## 12 video ideas
1. "Watch an agent close our month-end recon, then wait for my OK" - live run, pause at the approval gate.
2. "What the audit log shows after 100 AI actions" - scroll every draft, edit, approve, reject.
3. "Installing a private AI server in a client rack in 3 hours" - on-site timelapse, power and network checks.
4. "RM per hour saved: the real maths on one finance task" - spreadsheet on screen, inputs shown.
5. "5 things AI still cannot do in your ops team" - honest failures with screen recordings.
6. "The rejected drafts: why our human said no" - most useful catches by the approver.
7. "Finding repeat work in one afternoon" - workshop footage, sticky notes to task list.
8. "Your data never leaves the building: proof" - network capture during a private-server run.
9. "Invoice matching: AI vs our intern vs both" - timed side by side, error count.
10. "When the agent is unsure, what happens?" - low-confidence path to human queue.
11. "Week 1 to week 12 of a managed AI assistant" - metrics, incidents, fixes.
12. "Should you build, buy or hire for AI? A 5-minute decision guide" - founder whiteboard, no hype.

## Sources
https://sso.agc.gov.sg/Act/SCA2007
https://pdpc.gov.sg/news-and-events/press-room/2016/06/blanket-ban-on-b2b-marketing-messages-may-hinder-legitimate-business-activity
https://www.dlapiperdataprotection.com/?c=MY&t=law
https://www.skrine.com/insights/alerts/august-2025/mcmc-issues-public-consultation-paper-on-spam
https://dlapiperdataprotection.com/?c=ID&t=law
https://support.google.com/a/answer/81126
https://senders.yahooinc.com/best-practices/
https://support.microsoft.com/en-us/outlook/fix-ndr-error-550-5-7-515-in-outlook-com
https://www.rfc-editor.org/rfc/rfc8058
https://oag.ca.gov/sites/default/files/LinkedIn%20California%20Terms%20of%20Service%20Report%20--%20H2%202024.pdf/LinkedIn%20California%20Terms%20of%20Service%20Report%20--%20H2%202024.pdf
https://learn.microsoft.com/en-us/linkedin/marketing/community-management/community-management-overview
https://www.mof.gov.sg/policies/government-procurement/procurement-processes/
https://mof.gov.my/portal/pdf/TPPA/03-taklimat-mekanisme-pelaksanaan-perolehan-pematuhan-PPPK-bekalan-perkhidmatan.pdf
https://mof.gov.my/portal/pdf/bisnes/maklumat-pendaftaran-syarikat/jenis-dan-cara-perolehan-kerajaan.pdf
GitHub repos and licence files listed above (listmonk, n8n, twenty, espocrm, SuiteCRM-Core, mautic, postal, stalwart, reacher, cal.com)
