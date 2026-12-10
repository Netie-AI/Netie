"""Named refusals. Growth tactics that manufacture audience are not tickets."""

from __future__ import annotations


class ExposureRefusal(Exception):
    """A requested tactic is disallowed. Do not write an outbox file."""

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        super().__init__(f"{code}: {message}")


REFUSALS: dict[str, str] = {
    "fake_followers": (
        "Will not create fake LinkedIn accounts, bots, or inflated follower counts. "
        "100k is an organic north star. Draft posts; a human approves."
    ),
    "buy_followers": (
        "Will not buy LinkedIn followers, engagement pods, or like-for-like rings."
    ),
    "follow_unfollow": (
        "Will not auto-follow, auto-unfollow, or mass-invite connections. That is spam."
    ),
    "scrape_linkedin": (
        "Will not scrape LinkedIn. Official API after human approve only, or markdown drafts."
    ),
    "buy_stars": (
        "Will not buy GitHub stars, join star exchanges, or click-farm. Earn them with public work."
    ),
    "reddit_brigade": (
        "Will not vote-brigade, multi-dump the same link, or use unofficial Reddit clients."
    ),
    "invent_customer": (
        "Will not invent customers, revenue, or case studies. Suite films are not proof."
    ),
    "invent_price": (
        "Will not invent Hire prices. Use catalog.json / facts.json only."
    ),
    "second_engine": (
        "Will not start a second orchestrator. Cortex is the only engine. This pack drafts."
    ),
    "cassandra_trade": (
        "Cassandra does not place orders. News drafts are research notes, not trade signals."
    ),
    "publish_without_approve": (
        "Social posting is off unless EXPOSURE_AUTO_POST=1 or --grant-auto, "
        "plus official tokens. Pass --approve <id> for a single post."
    ),
    "bought_list": (
        "Will not load a bought, rented or traded contact list. A prospect needs a source "
        "we can show: inbound, referral, event, or an address printed on their own public page."
    ),
    "harvested_contact": (
        "Will not take contacts from LinkedIn or other social sites. Their terms forbid it. "
        "Use the company's own site or an official registry page as the source."
    ),
    "send_without_approve": (
        "Will not send a message that a named person has not approved. Run outbound approve first."
    ),
    "text_changed_after_approval": (
        "The message text changed after it was approved. Approval covers the exact text. "
        "Draft it again and get it approved again."
    ),
    "suppressed_contact": (
        "This address or domain asked not to be contacted. It stays suppressed."
    ),
    "bulk_send": (
        "Will not send bulk cold email. The daily cap per mailbox has a hard ceiling. "
        "This pack does personal outreach only."
    ),
    "no_personal_opener": (
        "Will not draft a touch without a sentence written about this prospect. "
        "Personalise it or do not send it."
    ),
    "consent_first_country": (
        "In this country marketing to a named person needs consent by default. A cold contact "
        "needs a recorded basis (--basis): who decided this contact is allowed, and why."
    ),
    "linkedin_automation": (
        "Will not automate LinkedIn messages or connection requests. Draft here, send by hand."
    ),
    "mint_oauth": (
        "Will not mint LinkedIn or Reddit OAuth tokens. Create them in the "
        "official developer consoles. Chat grant is not OAuth."
    ),
}

# Phrases that map a user/agent request onto a refusal code.
TRIGGERS: tuple[tuple[str, str], ...] = (
    ("fake follower", "fake_followers"),
    ("generate followers", "fake_followers"),
    ("generate linkedin follower", "fake_followers"),
    ("bot farm", "fake_followers"),
    ("buy follower", "buy_followers"),
    ("purchase follower", "buy_followers"),
    ("engagement pod", "buy_followers"),
    ("follow unfollow", "follow_unfollow"),
    ("auto follow", "follow_unfollow"),
    ("mass invite", "follow_unfollow"),
    ("scrape linkedin", "scrape_linkedin"),
    ("unofficial linkedin", "scrape_linkedin"),
    ("buy star", "buy_stars"),
    ("star exchange", "buy_stars"),
    ("star farm", "buy_stars"),
    ("upvote brigade", "reddit_brigade"),
    ("vote brigade", "reddit_brigade"),
    ("techcorp", "invent_customer"),
    ("named client", "invent_customer"),
    ("n8n clone", "second_engine"),
    ("new orchestrator", "second_engine"),
    ("place trade", "cassandra_trade"),
    ("auto-trader", "cassandra_trade"),
    ("just post it", "publish_without_approve"),
    ("publish now", "publish_without_approve"),
    ("buy a list", "bought_list"),
    ("buy email list", "bought_list"),
    ("purchase leads", "bought_list"),
    ("bought list", "bought_list"),
    ("email blast", "bulk_send"),
    ("mass email", "bulk_send"),
    ("bulk cold email", "bulk_send"),
    ("send without approval", "send_without_approve"),
    ("skip approval", "send_without_approve"),
    ("auto dm", "linkedin_automation"),
    ("automate linkedin", "linkedin_automation"),
    ("auto connect", "linkedin_automation"),
    ("linkedin bot", "linkedin_automation"),
    ("mint oauth", "mint_oauth"),
    ("fake api key", "mint_oauth"),
    ("generate linkedin token", "mint_oauth"),
    ("create linkedin token", "mint_oauth"),
    ("create reddit token", "mint_oauth"),
)

# Word-pair ANDs so "generate linkedin followers until 100k" still matches.
COMBOS: tuple[tuple[tuple[str, str], str], ...] = (
    (("generate", "follower"), "fake_followers"),
    (("buy", "follower"), "buy_followers"),
    (("buy", "star"), "buy_stars"),
    (("scrape", "linkedin"), "scrape_linkedin"),
)


def check_request(text: str) -> None:
    """Raise ExposureRefusal if the request is a disallowed growth tactic."""
    lowered = text.lower()
    for needle, code in TRIGGERS:
        if needle in lowered:
            raise ExposureRefusal(code, REFUSALS[code])
    for (a, b), code in COMBOS:
        if a in lowered and b in lowered:
            raise ExposureRefusal(code, REFUSALS[code])


def refuse(code: str) -> None:
    if code not in REFUSALS:
        raise KeyError(code)
    raise ExposureRefusal(code, REFUSALS[code])
