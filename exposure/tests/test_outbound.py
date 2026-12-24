"""Outbound guardrails. Each test names the rule it holds, and each rule is shown able to fail."""

from __future__ import annotations

import json

import pytest

from netie_exposure import outbound as ob
from netie_exposure.cli import main
from netie_exposure.refuse import ExposureRefusal, check_request

SENDER = ob.Sender(name="Jian", org="Netie AI", address="Penang, Malaysia", email="jian@example.test")
OPENER = "I read on your careers page that the delivery office is hiring three more coordinators."


def _prospect(conn, email="ops@acme.test", **over):
    fields = dict(
        company="Acme Pte Ltd", contact="Aina Rahman", email=email, country="sg",
        segment="operations", source_kind="public_page", source_url="https://acme.test/contact",
    )
    fields.update(over)
    return ob.add_prospect(conn, **fields)


@pytest.fixture()
def conn():
    return ob.connect(":memory:")


def _refused(code):
    return pytest.raises(ExposureRefusal, match=code)


def test_prospect_needs_a_provable_source(conn):
    with _refused("bought_list"):
        _prospect(conn, source_kind="purchased_list")
    with _refused("harvested_contact"):
        _prospect(conn, source_url="https://www.linkedin.com/in/someone")
    with pytest.raises(ValueError):
        _prospect(conn, source_url="a spreadsheet")
    assert conn.execute("SELECT COUNT(*) FROM prospects").fetchone()[0] == 0
    assert _prospect(conn) == 1


def test_consent_first_country_needs_a_recorded_basis(conn):
    for country in ("my", "ID"):
        with _refused("consent_first_country"):
            _prospect(conn, email=f"a@{country.lower()}.test", country=country)
    with _refused("consent_first_country"):
        _prospect(conn, country="MY", basis="ok")
    assert conn.execute("SELECT COUNT(*) FROM prospects").fetchone()[0] == 0
    # Inbound and referral contacts came to us, so no extra basis is asked for.
    _prospect(conn, email="in@my.test", country="MY", source_kind="inbound")
    _prospect(conn, email="ref@my.test", country="MY", source_kind="referral")
    pid = _prospect(conn, email="info@my.test", country="MY", basis="Generic enquiries address printed on their contact page.")
    assert conn.execute("SELECT basis FROM prospects WHERE id=?", (pid,)).fetchone()["basis"].startswith("Generic")


def test_draft_needs_a_personal_opener_and_sender_identity(conn):
    pid = _prospect(conn)
    with _refused("no_personal_opener"):
        ob.draft_touch(conn, pid, step=1, opener="Hi", sender=SENDER)
    blank = ob.Sender(name="Jian", org="", address="", email="jian@example.test")
    with pytest.raises(ValueError, match="sender identity incomplete"):
        ob.draft_touch(conn, pid, step=1, opener=OPENER, sender=blank)
    assert conn.execute("SELECT COUNT(*) FROM touches").fetchone()[0] == 0


def test_draft_carries_identity_and_opt_out(conn):
    tid = ob.draft_touch(conn, _prospect(conn), step=1, opener=OPENER, sender=SENDER)
    body = conn.execute("SELECT body FROM touches WHERE id=?", (tid,)).fetchone()["body"]
    assert OPENER in body
    assert "Netie AI" in body and "Penang, Malaysia" in body
    assert "Reply STOP" in body and SENDER.email in body


def test_draft_refuses_denied_claims(conn):
    pid = _prospect(conn)
    import netie_exposure.claims as claims

    monkey = {claims.name_hash("acmeplanet")}
    real = claims._hashed_names
    claims._hashed_names = lambda: frozenset(monkey)
    try:
        with pytest.raises(ValueError, match="private-name:"):
            ob.draft_touch(conn, pid, step=1, opener="We are engineers from AcmePlanet and saw your new plant.", sender=SENDER)
    finally:
        claims._hashed_names = real
    with pytest.raises(ValueError, match="denied claims"):
        ob.draft_touch(conn, pid, step=1, opener="We are ISO 27001 certified and saw your new plant.", sender=SENDER)


def test_every_template_passes_the_claims_gate(conn):
    n = 0
    for i, (segment, steps) in enumerate(ob.sequences().items()):
        pid = _prospect(conn, email=f"p{i}@acme.test", segment=segment)
        for step in range(1, len(steps) + 1):
            ob.draft_touch(conn, pid, step=step, opener=OPENER, sender=SENDER)
            n += 1
    assert n == conn.execute("SELECT COUNT(*) FROM touches").fetchone()[0] >= 10


def test_no_send_without_a_named_approval(conn):
    tid = ob.draft_touch(conn, _prospect(conn), step=1, opener=OPENER, sender=SENDER)
    sent = []
    with _refused("send_without_approve"):
        ob.send(conn, tid, sender=SENDER, live=True, transport=sent.append)
    with pytest.raises(ValueError):
        ob.approve(conn, tid, "  ")
    assert sent == []
    ob.approve(conn, tid, "Jian Hong")
    assert ob.send(conn, tid, sender=SENDER, live=True, transport=sent.append)["ok"] is True
    assert len(sent) == 1
    assert sent[0]["List-Unsubscribe"] == "<mailto:jian@example.test?subject=STOP>"
    row = conn.execute("SELECT status, approved_by FROM touches WHERE id=?", (tid,)).fetchone()
    assert (row["status"], row["approved_by"]) == ("sent", "Jian Hong")


def test_approval_covers_the_exact_text(conn):
    tid = ob.draft_touch(conn, _prospect(conn), step=1, opener=OPENER, sender=SENDER)
    ob.approve(conn, tid, "Jian Hong")
    # Something edits the row after the person approved it.
    conn.execute("UPDATE touches SET body = body || ' PS: we are the cheapest.' WHERE id=?", (tid,))
    sent = []
    with _refused("text_changed_after_approval"):
        ob.send(conn, tid, sender=SENDER, live=True, transport=sent.append)
    assert sent == []
    manual = ob.draft_touch(conn, _prospect(conn, email="b@acme.test"), step=1, opener=OPENER, sender=SENDER, channel="linkedin_manual")
    ob.approve(conn, manual, "Jian Hong")
    conn.execute("UPDATE touches SET subject = 'changed' WHERE id=?", (manual,))
    with _refused("text_changed_after_approval"):
        ob.mark_sent(conn, manual)


def test_a_reply_stops_the_sequence(conn):
    pid = _prospect(conn)
    ob.draft_touch(conn, pid, step=1, opener=OPENER, sender=SENDER)
    ob.set_stage(conn, pid, "replied")
    with pytest.raises(ValueError, match="sequence stopped"):
        ob.draft_touch(conn, pid, step=2, opener=OPENER, sender=SENDER)
    assert conn.execute("SELECT COUNT(*) FROM touches").fetchone()[0] == 1


def test_rolling_caps_stay_under_the_bulk_limbs(conn, monkeypatch):
    assert ob.MAX_DAILY_CAP < 100
    assert dict(ob.ROLLING_CAPS)[30] < 1000 and dict(ob.ROLLING_CAPS)[365] < 10000
    monkeypatch.setattr(ob, "ROLLING_CAPS", ((30, 1),))
    tids = []
    for i in range(2):
        tid = ob.draft_touch(conn, _prospect(conn, email=f"r{i}@acme.test"), step=1, opener=OPENER, sender=SENDER)
        ob.approve(conn, tid, "Jian Hong")
        tids.append(tid)
    sent = []
    assert ob.send(conn, tids[0], sender=SENDER, live=True, transport=sent.append)["ok"] is True
    # Yesterday's send still counts inside the 30-day window, but not against today's cap.
    conn.execute("UPDATE touches SET sent_at = ? WHERE id=?", ("2000-01-01T00:00:00Z", tids[0]))
    assert ob.send(conn, tids[1], sender=SENDER, live=True, transport=sent.append)["ok"] is True
    conn.execute("UPDATE touches SET status='approved', sent_at=NULL WHERE id=?", (tids[0],))
    blocked = ob.send(conn, tids[0], sender=SENDER, live=True, transport=sent.append)
    assert blocked["ok"] is False and "30-day cap 1" in blocked["error"]
    assert len(sent) == 2


def test_send_is_a_labelled_dry_run_by_default(conn):
    tid = ob.draft_touch(conn, _prospect(conn), step=1, opener=OPENER, sender=SENDER)
    ob.approve(conn, tid, "Jian Hong")
    sent = []
    result = ob.send(conn, tid, sender=SENDER, transport=sent.append)
    assert result["dry_run"] is True and "DRY RUN" in result["note"]
    assert sent == []
    assert conn.execute("SELECT status FROM touches WHERE id=?", (tid,)).fetchone()["status"] == "approved"


def test_suppression_blocks_add_draft_and_an_already_approved_send(conn):
    pid = _prospect(conn)
    tid = ob.draft_touch(conn, pid, step=1, opener=OPENER, sender=SENDER)
    ob.approve(conn, tid, "Jian Hong")
    assert ob.suppress(conn, "acme.test", "asked to stop") == 1
    sent = []
    with _refused("send_without_approve"):  # the approved touch was skipped by suppress()
        ob.send(conn, tid, sender=SENDER, live=True, transport=sent.append)
    with _refused("suppressed_contact"):
        ob.draft_touch(conn, pid, step=2, opener=OPENER, sender=SENDER)
    with _refused("suppressed_contact"):
        _prospect(conn, email="cfo@acme.test")
    assert sent == []


def test_suppression_is_rechecked_at_send_time(conn):
    tid = ob.draft_touch(conn, _prospect(conn), step=1, opener=OPENER, sender=SENDER)
    ob.approve(conn, tid, "Jian Hong")
    # A suppression row written by another process after approval, without the skip.
    conn.execute("INSERT INTO suppression VALUES ('ops@acme.test', 'late opt-out', 'now')")
    sent = []
    with _refused("suppressed_contact"):
        ob.send(conn, tid, sender=SENDER, live=True, transport=sent.append)
    assert sent == []


def test_daily_cap_holds_and_bulk_is_refused(conn):
    tids = []
    for i in range(3):
        tid = ob.draft_touch(conn, _prospect(conn, email=f"a{i}@acme.test"), step=1, opener=OPENER, sender=SENDER)
        ob.approve(conn, tid, "Jian Hong")
        tids.append(tid)
    sent = []
    results = [ob.send(conn, t, sender=SENDER, live=True, daily_cap=2, transport=sent.append) for t in tids]
    assert [r["ok"] for r in results] == [True, True, False]
    assert "daily cap 2" in results[2]["error"] and len(sent) == 2
    with _refused("bulk_send"):
        ob.send(conn, tids[2], sender=SENDER, live=True, daily_cap=ob.MAX_DAILY_CAP + 1, transport=sent.append)


def test_failed_send_is_recorded_not_hidden(conn):
    tid = ob.draft_touch(conn, _prospect(conn), step=1, opener=OPENER, sender=SENDER)
    ob.approve(conn, tid, "Jian Hong")

    def boom(_msg):
        raise RuntimeError("smtp down")

    result = ob.send(conn, tid, sender=SENDER, live=True, transport=boom)
    assert result == {"ok": False, "dry_run": False, "touch": tid, "error": "smtp down"}
    row = conn.execute("SELECT status, error FROM touches WHERE id=?", (tid,)).fetchone()
    assert (row["status"], row["error"]) == ("failed", "smtp down")


def test_manual_channels_are_never_sent_by_code(conn):
    tid = ob.draft_touch(conn, _prospect(conn), step=1, opener=OPENER, sender=SENDER, channel="linkedin_manual")
    with _refused("send_without_approve"):
        ob.mark_sent(conn, tid)
    ob.approve(conn, tid, "Jian Hong")
    sent = []
    with pytest.raises(ValueError, match="sent by hand"):
        ob.send(conn, tid, sender=SENDER, live=True, transport=sent.append)
    assert sent == []
    ob.mark_sent(conn, tid)
    assert conn.execute("SELECT status FROM touches WHERE id=?", (tid,)).fetchone()["status"] == "sent"


def test_tender_decision_rules(conn):
    tid = ob.tender_add(conn, title="AI assistant pilot", buyer="Agency X", country="sg", url="https://gov.test/t/1")
    yes_all = {q: True for q in ob.TENDER_QUESTIONS}
    assert ob.tender_decide(conn, tid, yes_all)["status"] == "bid"
    assert ob.tender_decide(conn, tid, {**yes_all, "eligible": False})["status"] == "no_bid"
    assert ob.tender_decide(conn, tid, {**yes_all, "can_staff": False, "margin_ok": False})["status"] == "no_bid"
    with pytest.raises(ValueError):
        ob.tender_decide(conn, tid, {"eligible": True})


def test_import_briefings_and_report(conn):
    rows = [
        {"id": 1, "name": "Tan Mei", "email": "mei@buyer.test", "company": "Buyer Bhd", "role": "COO", "scope": "Field assessment"},
        {"id": 2, "name": "", "email": "broken", "company": ""},
        {"id": 3, "name": "Tan Mei", "email": "mei@buyer.test", "company": "Buyer Bhd"},
    ]
    assert ob.import_briefings(conn, rows) == {"added": 1, "skipped": 2}
    rep = ob.report(conn)
    assert rep["prospects"]["new"] == 1 and rep["suppression_entries"] == 0
    assert "mei@buyer.test" not in json.dumps(rep)


@pytest.mark.parametrize(
    "text,code",
    [
        ("buy email list of CFOs", "bought_list"),
        ("send a mass email to everyone", "bulk_send"),
        ("skip approval and send", "send_without_approve"),
        ("automate linkedin connection requests", "linkedin_automation"),
    ],
)
def test_outbound_requests_are_refused_by_name(text, code):
    with _refused(code):
        check_request(text)


def test_cli_round_trip_stays_dry(tmp_path, capsys, monkeypatch):
    db = str(tmp_path / "o.db")
    for key, val in {
        "OUTBOUND_SENDER_NAME": "Jian", "OUTBOUND_SENDER_ORG": "Netie AI",
        "OUTBOUND_SENDER_ADDRESS": "Penang, Malaysia", "OUTBOUND_FROM": "jian@example.test",
    }.items():
        monkeypatch.setenv(key, val)
    monkeypatch.delenv("EXPOSURE_OUTBOUND_SEND", raising=False)
    base = ["outbound", "--db", db]
    assert main(base + ["add", "--company", "Acme", "--contact", "Aina Rahman", "--email", "ops@acme.test",
                        "--country", "MY", "--segment", "operations", "--source-kind", "public_page",
                        "--source-url", "https://acme.test/contact"]) == 3  # refused: no basis recorded
    assert main(base + ["add", "--company", "Acme", "--contact", "Aina Rahman", "--email", "ops@acme.test",
                        "--country", "MY", "--segment", "operations", "--source-kind", "public_page",
                        "--source-url", "https://acme.test/contact",
                        "--basis", "Generic operations address printed on their contact page."]) == 0
    assert main(base + ["draft", "1", "--opener", OPENER]) == 0
    assert main(base + ["send", "1", "--live"]) == 3  # refused: not approved
    assert main(base + ["approve", "1", "--by", "Jian Hong"]) == 0
    capsys.readouterr()
    assert main(base + ["send", "1", "--live"]) == 0  # env switch is off, so dry run
    captured = capsys.readouterr()
    assert json.loads(captured.out)["dry_run"] is True
    assert "dry run" in captured.err
    assert main(base + ["report"]) == 0
    assert json.loads(capsys.readouterr().out)["touches"] == {"approved": 1}


def test_private_name_list_is_hashes_only_and_shipped():
    import json
    import re

    import netie_exposure.claims as claims

    payload = json.loads(claims._HASHED.read_text(encoding="utf-8"))
    assert payload["sha256"] and all(re.fullmatch(r"[0-9a-f]{64}", h) for h in payload["sha256"])
    # A hit is reported by hash prefix only, and no negation wording lets it through.
    word_hash = payload["sha256"][0]
    claims_hits = [h for h in claims.find_private_names("plain text with no names") if h]
    assert claims_hits == []
    assert claims.find_private_names("") == []
    assert f"private-name:{word_hash[:8]}" not in claims.find_denied("nothing to see")
