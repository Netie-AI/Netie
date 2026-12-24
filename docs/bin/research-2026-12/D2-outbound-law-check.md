# D2. Outbound law and platform rules: main-session check

Checked 10 Dec 2026 by the main session from search-result excerpts of the pages below. Excerpts only:
the full pages were not read. Not legal advice. A lawyer confirms before the first live send.

## Verified from excerpts

Singapore
- The Spam Control Act 2007 is aimed at unsolicited commercial electronic messages sent in bulk. Section 6
  deems sending "in bulk" when more than 100 messages with the same or similar subject matter go out within
  the period the section names (the excerpt cut off before the period and the other limbs).
  https://sso.agc.gov.sg/Act/SCA2007
- For bulk commercial email the IMDA checklist expects the subject to begin with the "<ADV> " label, the
  marketer's physical address in the body, and an unsubscribe feature that is easy to find, in English and
  working. https://www.imda.gov.sg/assets/91e5f59f-56af-4e87-8158-5f8047831fd6.pdf
- IMDA describes spam as unsolicited commercial electronic messages sent in bulk, and says breaking the
  labelling and unsubscribe rules can lead to civil penalties.
  https://imda.gov.sg/infocomm-regulation-and-guides/unsolicited-communications/best-practices-for-organisations
- An unsubscribe request has a compliance period of 10 business days (law-firm summary).
  https://mondaq.com/advertising-marketing--branding/48260/

Malaysia
- PDPA 2010 section 43 gives a person the right to stop direct marketing to them. "Direct marketing" covers
  advertising or marketing material directed to particular individuals by whatever means.
  https://database.cyberpolicyportal.org/en/entity/xxt1d21fjs?page=44
- One Malaysian law firm's reading: calling, texting or emailing an individual for marketing without consent
  is technically a PDPA breach, and the regulator's 2014 proposal paper took the view that prior consent is
  needed. https://dnh.com.my/direct-marketing-and-personal-data-protection-in-malaysia/
- A regional compliance summary says the Malaysian PDPA has no carve-out for business contact data and
  consent is the default. https://resources.rework.com/libraries/outbound-prospecting/cold-outreach-compliance-in-southeast-asia
- MCMC has consulted on a framework for unsolicited commercial electronic messages covering consent and
  labelling. Under the proposal, implied consent can come from an existing or prior relationship.
  https://www.rajahtannasia.com/viewpoints/news-alert-malaysian-communications-and-multimedia-commission-issues-public-consultation-paper-on-proposed-regulatory-framework-for-unsolicited-commercial-electronic-messages/
  and https://insightplus.bakermckenzie.com/bm/data-technology/malaysia-proposed-new-regulatory-framework-against-unsolicited-commercial-electronic-messages

Mailbox providers
- Gmail: every sender needs SPF or DKIM. Bulk senders need SPF, DKIM and DMARC. Senders above 5,000
  messages a day must support one-click unsubscribe on marketing mail. https://support.google.com/a/answer/81126
- Gmail: keep the user-reported spam rate under 0.1% and never let it reach 0.3%.
  https://support.google.com/mail/answer/14229414
- Unsubscribe requests are expected to be honoured within 48 hours. https://support.google.com/mail/answer/14229414

LinkedIn
- LinkedIn does not permit third-party software, bots, browser plug-ins or extensions that scrape or
  automate activity. Accounts that use them risk restriction or shutdown.
  https://www.linkedin.com/help/linkedin/answer/a1341387

## Not confirmed

- The other limbs of the Singapore "bulk" definition (longer windows) and whether a non-bulk cold email needs
  any label. Read section 6 and the Second Schedule in full.
- Whether Singapore's PDPA business-contact exclusion covers the addresses we would use.
- Whether the MCMC framework is in force and what it finally requires.
- Whether a role address such as info@ counts as personal data in Malaysia.
- Indonesia: consent basis for B2B outreach.
- Yahoo and Microsoft sender rules (only a vendor summary seen).

## What this means for the pipeline

1. Malaysia is consent-first. A cold email to a named person there has no clear basis. Prefer inbound,
   referral with permission, people met at events, and generic business addresses, until a lawyer says otherwise.
2. Singapore tolerates unsolicited commercial email, with rules that bite at bulk volume. The pack's ceiling
   of 30 a day per mailbox stays under the 100-message limb. It was not checked against the longer windows.
3. Every message already carries sender identity, a postal address and a stop line. Keep that even where it
   is not strictly required.
4. Authenticate the sending domain (SPF, DKIM, DMARC) before the first send, at any volume.
5. LinkedIn stays manual. Drafts in the pack, sending by hand.
