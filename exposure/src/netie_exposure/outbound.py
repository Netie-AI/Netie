"""Outbound pipeline: prospects -> drafted touches -> human approval -> send.

Sending is OFF by default. Nothing here scrapes, buys a list, or sends a message a
named human did not approve. Personal data lives in a SQLite file outside the repo
(EXPOSURE_OUTBOUND_DB, default ~/.netie/outbound.db). Stdlib only.

Manual channels (linkedin_manual, whatsapp_manual) are draft-and-record only: a person
sends the message by hand and marks it sent. There is no automation path for them.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import smtplib
import sqlite3
import urllib.parse
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path
from typing import Any, Callable

from netie_exposure.claims import assert_clean
from netie_exposure.refuse import refuse

_DATA = Path(__file__).resolve().parent / "data" / "sequences.json"

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
STAGES = ("new", "drafted", "contacted", "replied", "meeting", "proposal", "won", "lost", "suppressed")
CHANNELS = ("email", "linkedin_manual", "whatsapp_manual")
# Where a contact may come from. "public_page" means the address is printed on the
# prospect's own site or an official registry page, recorded in source_url.
SOURCE_KINDS = ("inbound", "referral", "event", "public_page", "registry", "tender")
# Hosts whose terms forbid harvesting contacts. A source_url on one of these is a scrape.
NO_HARVEST_HOSTS = ("linkedin.com", "facebook.com", "instagram.com")
# Cold sources: we found the contact, they did not come to us.
COLD_KINDS = ("public_page", "registry", "tender")
# Countries where marketing to a named person needs consent by default and no business-contact
# carve-out was confirmed (docs/bin/research-2026-12/D2-outbound-law-check.md). A cold contact
# there needs a recorded basis: who decided this contact is allowed, and why. A lawyer's
# sign-off is the way to remove a country from this tuple.
CONSENT_FIRST = ("MY", "ID")
# Hard ceiling per mailbox per day. The pack does personal outreach, never bulk mail.
MAX_DAILY_CAP = 30
DEFAULT_DAILY_CAP = 15
# Rolling ceilings across all touches. Singapore's Spam Control Act treats same-or-similar
# messages as bulk above 100 in 24 hours, 1,000 in 30 days or 10,000 in a year
# (docs/bin/research-2026-12/D-outbound-marketing.md). These stay under each limb.
ROLLING_CAPS = ((30, 900), (365, 9000))
# A reply or a decision ends the sequence. No further touch is drafted.
SEQUENCE_STOPPED = ("replied", "meeting", "proposal", "won", "lost")
TENDER_QUESTIONS = (
    "buyer_known",        # we have spoken to someone at the buyer
    "scope_fits",         # at least 70 percent of scope is a listed Netie service
    "eligible",           # we hold every mandatory registration and document
    "can_staff",          # named people are free for the delivery window
    "reference_ok",       # we can meet the reference or track-record requirement
    "margin_ok",          # price to win still clears our floor
)


@dataclass(frozen=True)
class Sender:
    """Who the message is from. All four fields are required before a draft is written."""

    name: str
    org: str
    address: str  # postal address of the sending business
    email: str

    @classmethod
    def from_env(cls) -> "Sender":
        return cls(
            name=os.environ.get("OUTBOUND_SENDER_NAME", ""),
            org=os.environ.get("OUTBOUND_SENDER_ORG", ""),
            address=os.environ.get("OUTBOUND_SENDER_ADDRESS", ""),
            email=os.environ.get("OUTBOUND_FROM", ""),
        )

    def missing(self) -> list[str]:
        return [k for k in ("name", "org", "address", "email") if not getattr(self, k).strip()]


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def default_db_path() -> Path:
    return Path(os.environ.get("EXPOSURE_OUTBOUND_DB", str(Path.home() / ".netie" / "outbound.db")))


def connect(path: str | Path | None = None) -> sqlite3.Connection:
    target = Path(path) if path else default_db_path()
    if str(target) != ":memory:":
        target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS prospects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL, contact TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
            role TEXT, country TEXT NOT NULL, segment TEXT NOT NULL,
            source_kind TEXT NOT NULL, source_url TEXT NOT NULL, basis TEXT,
            stage TEXT NOT NULL DEFAULT 'new', note TEXT, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS touches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prospect_id INTEGER NOT NULL REFERENCES prospects(id),
            step INTEGER NOT NULL, channel TEXT NOT NULL,
            subject TEXT NOT NULL, body TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'draft',
            approved_by TEXT, approved_at TEXT, approved_hash TEXT, sent_at TEXT, error TEXT,
            created_at TEXT NOT NULL,
            UNIQUE (prospect_id, step, channel)
        );
        CREATE TABLE IF NOT EXISTS suppression (
            value TEXT PRIMARY KEY, reason TEXT NOT NULL, created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS tenders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, buyer TEXT NOT NULL, country TEXT NOT NULL,
            url TEXT NOT NULL UNIQUE, closes TEXT,
            status TEXT NOT NULL DEFAULT 'watch', score INTEGER, answers TEXT,
            created_at TEXT NOT NULL
        );
        """
    )
    return conn


def _http_url(url: str) -> urllib.parse.SplitResult:
    parts = urllib.parse.urlsplit(url.strip())
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ValueError(f"source_url must be an http(s) URL, got {url!r}")
    return parts


def text_hash(subject: str, body: str) -> str:
    return hashlib.sha256((subject + "\n" + body).encode("utf-8")).hexdigest()


def is_suppressed(conn: sqlite3.Connection, email: str) -> bool:
    email = email.strip().lower()
    domain = email.rsplit("@", 1)[-1]
    row = conn.execute("SELECT 1 FROM suppression WHERE value IN (?, ?)", (email, domain)).fetchone()
    return row is not None


def add_prospect(
    conn: sqlite3.Connection,
    *,
    company: str,
    contact: str,
    email: str,
    country: str,
    segment: str,
    source_kind: str,
    source_url: str,
    role: str = "",
    note: str = "",
    basis: str = "",
) -> int:
    """Store one prospect. Refuses bought lists, harvested contacts and suppressed addresses.

    In a consent-first country a cold contact also needs `basis`: a sentence recording why
    this person may be contacted (for example "generic enquiries address on their site" or
    "counsel advised B2B role contacts are acceptable, memo of <date>").
    """
    email = email.strip().lower()
    if not EMAIL_RE.match(email):
        raise ValueError(f"invalid email {email!r}")
    if source_kind in ("purchased_list", "bought_list", "rented_list"):
        refuse("bought_list")
    if source_kind not in SOURCE_KINDS:
        raise ValueError(f"source_kind must be one of {SOURCE_KINDS}")
    host = _http_url(source_url).netloc.lower()
    if any(host == h or host.endswith("." + h) for h in NO_HARVEST_HOSTS):
        refuse("harvested_contact")
    if segment not in sequences():
        raise ValueError(f"segment must be one of {sorted(sequences())}")
    if not company.strip() or not contact.strip():
        raise ValueError("company and contact are required")
    if is_suppressed(conn, email):
        refuse("suppressed_contact")
    country = country.strip().upper()
    if country in CONSENT_FIRST and source_kind in COLD_KINDS and len(basis.strip()) < 15:
        refuse("consent_first_country")
    with conn:
        cur = conn.execute(
            "INSERT INTO prospects (company, contact, email, role, country, segment, source_kind,"
            " source_url, basis, note, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (company.strip(), contact.strip(), email, role.strip(), country, segment,
             source_kind, source_url.strip(), basis.strip(), note.strip(), _now()),
        )
    return int(cur.lastrowid)


def suppress(conn: sqlite3.Connection, value: str, reason: str) -> int:
    """Add an email or a whole domain to the suppression list. Returns prospects touched."""
    value = value.strip().lower()
    if not value or not reason.strip():
        raise ValueError("value and reason are required")
    like = value if "@" in value else f"%@{value}"
    with conn:
        conn.execute(
            "INSERT OR IGNORE INTO suppression (value, reason, created_at) VALUES (?,?,?)",
            (value, reason.strip(), _now()),
        )
        ids = [r["id"] for r in conn.execute("SELECT id FROM prospects WHERE email LIKE ?", (like,))]
        for pid in ids:
            conn.execute("UPDATE prospects SET stage='suppressed' WHERE id=?", (pid,))
            conn.execute(
                "UPDATE touches SET status='skipped', error='suppressed' WHERE prospect_id=?"
                " AND status IN ('draft','approved')",
                (pid,),
            )
    return len(ids)


def sequences() -> dict[str, list[dict[str, str]]]:
    return json.loads(_DATA.read_text(encoding="utf-8"))["segments"]


def _footer(sender: Sender) -> str:
    return (
        f"\n\n{sender.name}\n{sender.org}\n{sender.address}\n"
        f"You are receiving this because of your role at your company. "
        f"Reply STOP or write to {sender.email} and I will not contact you again."
    )


def draft_touch(
    conn: sqlite3.Connection,
    prospect_id: int,
    *,
    step: int,
    opener: str,
    sender: Sender,
    channel: str = "email",
) -> int:
    """Write one draft. The opener is a sentence a person or agent wrote about THIS prospect."""
    if channel not in CHANNELS:
        raise ValueError(f"channel must be one of {CHANNELS}")
    if sender.missing():
        raise ValueError("sender identity incomplete: " + ", ".join(sender.missing()))
    if len(opener.strip()) < 20:
        refuse("no_personal_opener")
    row = conn.execute("SELECT * FROM prospects WHERE id=?", (prospect_id,)).fetchone()
    if row is None:
        raise KeyError(f"no prospect {prospect_id}")
    if row["stage"] == "suppressed" or is_suppressed(conn, row["email"]):
        refuse("suppressed_contact")
    if row["stage"] in SEQUENCE_STOPPED:
        raise ValueError(f"sequence stopped: prospect is at stage {row['stage']!r}. Write to them by hand.")
    steps = sequences()[row["segment"]]
    if not 1 <= step <= len(steps):
        raise ValueError(f"step must be 1..{len(steps)} for segment {row['segment']}")
    template = steps[step - 1]
    fields = {
        "first_name": row["contact"].split()[0],
        "company": row["company"],
        "opener": opener.strip(),
        "sender_name": sender.name,
        "sender_org": sender.org,
    }
    subject = assert_clean(template["subject"].format(**fields))
    body = assert_clean(template["body"].format(**fields) + _footer(sender))
    with conn:
        cur = conn.execute(
            "INSERT INTO touches (prospect_id, step, channel, subject, body, created_at)"
            " VALUES (?,?,?,?,?,?)",
            (prospect_id, step, channel, subject, body, _now()),
        )
        conn.execute("UPDATE prospects SET stage='drafted' WHERE id=? AND stage='new'", (prospect_id,))
    return int(cur.lastrowid)


def approve(conn: sqlite3.Connection, touch_id: int, approver: str) -> None:
    """A named human approves one draft. This is the only path from draft to sendable.

    The approval is bound to the exact text: a hash of subject and body is stored, and
    send() refuses if the text no longer matches it.
    """
    if not approver.strip():
        raise ValueError("approver name is required")
    row = conn.execute("SELECT subject, body FROM touches WHERE id=? AND status='draft'", (touch_id,)).fetchone()
    if row is None:
        raise KeyError(f"touch {touch_id} is not a draft")
    with conn:
        conn.execute(
            "UPDATE touches SET status='approved', approved_by=?, approved_at=?, approved_hash=? WHERE id=?",
            (approver.strip(), _now(), text_hash(row["subject"], row["body"]), touch_id),
        )


def sent_since(conn: sqlite3.Connection, days: int) -> int:
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM touches WHERE channel='email' AND status='sent' AND sent_at >= ?", (since,)
    ).fetchone()
    return int(row["n"])


def sent_today(conn: sqlite3.Connection) -> int:
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    row = conn.execute(
        "SELECT COUNT(*) AS n FROM touches WHERE channel='email' AND status='sent' AND sent_at LIKE ?",
        (day + "%",),
    ).fetchone()
    return int(row["n"])


def _smtp_send(msg: EmailMessage) -> None:
    host = os.environ.get("SMTP_HOST", "")
    user = os.environ.get("SMTP_USER", "")
    password = os.environ.get("SMTP_PASS", "")
    if not (host and user and password):
        raise RuntimeError("SMTP_HOST, SMTP_USER and SMTP_PASS are required to send")
    with smtplib.SMTP_SSL(host, int(os.environ.get("SMTP_PORT", "465")), timeout=30) as smtp:
        smtp.login(user, password)
        smtp.send_message(msg)


def send(
    conn: sqlite3.Connection,
    touch_id: int,
    *,
    sender: Sender,
    live: bool = False,
    daily_cap: int = DEFAULT_DAILY_CAP,
    transport: Callable[[EmailMessage], None] | None = None,
) -> dict[str, Any]:
    """Send one approved email touch. Without live=True this is a labelled dry run."""
    if daily_cap > MAX_DAILY_CAP:
        refuse("bulk_send")
    row = conn.execute(
        "SELECT t.*, p.email, p.stage FROM touches t JOIN prospects p ON p.id=t.prospect_id WHERE t.id=?",
        (touch_id,),
    ).fetchone()
    if row is None:
        raise KeyError(f"no touch {touch_id}")
    if row["status"] != "approved" or not row["approved_by"]:
        refuse("send_without_approve")
    if row["approved_hash"] != text_hash(row["subject"], row["body"]):
        refuse("text_changed_after_approval")
    if row["channel"] != "email":
        raise ValueError(f"{row['channel']} is sent by hand. Use mark_sent after a person sends it.")
    if row["stage"] == "suppressed" or is_suppressed(conn, row["email"]):
        refuse("suppressed_contact")
    if sender.missing():
        raise ValueError("sender identity incomplete: " + ", ".join(sender.missing()))
    if not live:
        return {"ok": True, "dry_run": True, "touch": touch_id, "to": row["email"], "note": "DRY RUN. Nothing was sent."}
    if sent_today(conn) >= daily_cap:
        return {"ok": False, "dry_run": False, "touch": touch_id, "error": f"daily cap {daily_cap} reached"}
    for days, cap in ROLLING_CAPS:
        if sent_since(conn, days) >= cap:
            return {"ok": False, "dry_run": False, "touch": touch_id, "error": f"{days}-day cap {cap} reached"}
    msg = EmailMessage()
    msg["From"] = f"{sender.name} <{sender.email}>"
    msg["To"] = row["email"]
    msg["Subject"] = row["subject"]
    msg["List-Unsubscribe"] = f"<mailto:{sender.email}?subject=STOP>"
    msg.set_content(row["body"])
    try:
        (transport or _smtp_send)(msg)
    except Exception as exc:  # recorded on the row and returned, never hidden
        with conn:
            conn.execute("UPDATE touches SET status='failed', error=? WHERE id=?", (str(exc)[:500], touch_id))
        return {"ok": False, "dry_run": False, "touch": touch_id, "error": str(exc)}
    _record_sent(conn, touch_id, row["prospect_id"])
    return {"ok": True, "dry_run": False, "touch": touch_id, "to": row["email"]}


def _record_sent(conn: sqlite3.Connection, touch_id: int, prospect_id: int) -> None:
    with conn:
        conn.execute("UPDATE touches SET status='sent', sent_at=? WHERE id=?", (_now(), touch_id))
        conn.execute(
            "UPDATE prospects SET stage='contacted' WHERE id=? AND stage IN ('new','drafted')", (prospect_id,)
        )


def mark_sent(conn: sqlite3.Connection, touch_id: int) -> None:
    """Record that a person sent an approved manual-channel message by hand."""
    row = conn.execute("SELECT * FROM touches WHERE id=?", (touch_id,)).fetchone()
    if row is None:
        raise KeyError(f"no touch {touch_id}")
    if row["status"] != "approved":
        refuse("send_without_approve")
    if row["approved_hash"] != text_hash(row["subject"], row["body"]):
        refuse("text_changed_after_approval")
    if row["channel"] == "email":
        raise ValueError("email touches are sent with send(), not mark_sent()")
    _record_sent(conn, touch_id, row["prospect_id"])


def set_stage(conn: sqlite3.Connection, prospect_id: int, stage: str) -> None:
    if stage not in STAGES or stage == "suppressed":
        raise ValueError(f"stage must be one of {STAGES[:-1]} (use suppress() to suppress)")
    with conn:
        cur = conn.execute("UPDATE prospects SET stage=? WHERE id=? AND stage!='suppressed'", (stage, prospect_id))
    if cur.rowcount != 1:
        raise KeyError(f"prospect {prospect_id} not found or suppressed")


def import_briefings(conn: sqlite3.Connection, rows: list[dict[str, Any]], *, site: str = "https://netie.ai/") -> dict[str, int]:
    """Turn briefing requests from the leads API into inbound prospects. Skips, never overwrites."""
    added = skipped = 0
    for item in rows:
        try:
            add_prospect(
                conn,
                company=str(item.get("company") or ""),
                contact=str(item.get("name") or ""),
                email=str(item.get("email") or ""),
                role=str(item.get("role") or ""),
                country=str(item.get("country") or "NA"),
                segment="operations",
                source_kind="inbound",
                source_url=site,
                note=f"briefing #{item.get('id')}: {item.get('scope') or ''}",
            )
            added += 1
        except (ValueError, sqlite3.IntegrityError):
            skipped += 1
    return {"added": added, "skipped": skipped}


def tender_add(conn: sqlite3.Connection, *, title: str, buyer: str, country: str, url: str, closes: str = "") -> int:
    _http_url(url)
    with conn:
        cur = conn.execute(
            "INSERT INTO tenders (title, buyer, country, url, closes, created_at) VALUES (?,?,?,?,?,?)",
            (title.strip(), buyer.strip(), country.strip().upper(), url.strip(), closes.strip(), _now()),
        )
    return int(cur.lastrowid)


def tender_decide(conn: sqlite3.Connection, tender_id: int, answers: dict[str, bool]) -> dict[str, Any]:
    """Bid or no-bid. Not eligible is always no-bid. Otherwise bid at 5 of 6 or better."""
    unknown = set(answers) - set(TENDER_QUESTIONS)
    missing = set(TENDER_QUESTIONS) - set(answers)
    if unknown or missing:
        raise ValueError(f"answer exactly {TENDER_QUESTIONS}")
    score = sum(1 for v in answers.values() if v)
    status = "bid" if answers["eligible"] and score >= 5 else "no_bid"
    with conn:
        cur = conn.execute(
            "UPDATE tenders SET status=?, score=?, answers=? WHERE id=?",
            (status, score, json.dumps(answers, sort_keys=True), tender_id),
        )
    if cur.rowcount != 1:
        raise KeyError(f"no tender {tender_id}")
    return {"tender": tender_id, "score": score, "status": status}


def report(conn: sqlite3.Connection) -> dict[str, Any]:
    """The funnel the founder reads. Counts only, no personal data."""
    stages = {s: 0 for s in STAGES}
    for row in conn.execute("SELECT stage, COUNT(*) AS n FROM prospects GROUP BY stage"):
        stages[row["stage"]] = row["n"]
    touches = {r["status"]: r["n"] for r in conn.execute("SELECT status, COUNT(*) AS n FROM touches GROUP BY status")}
    tenders = {r["status"]: r["n"] for r in conn.execute("SELECT status, COUNT(*) AS n FROM tenders GROUP BY status")}
    suppressed = conn.execute("SELECT COUNT(*) AS n FROM suppression").fetchone()["n"]
    return {
        "sending": "off unless --live and EXPOSURE_OUTBOUND_SEND=1",
        "prospects": stages,
        "touches": touches,
        "tenders": tenders,
        "suppression_entries": suppressed,
        "sent_today": sent_today(conn),
        "daily_cap_default": DEFAULT_DAILY_CAP,
    }
